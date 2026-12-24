#!/usr/bin/env python3
"""Run testcases on the test node (Python 3.8+, POSIX, Bash). Only run files you trust."""
import argparse
import atexit
import contextlib
import ctypes
import datetime
import heapq
import json
import math
import operator
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import socket
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, localcontext
from html import escape

SKILL = Path(__file__).resolve().parents[1]
if SKILL.name == "references":  # Running the template directly from references/skeleton/.
    SKILL = SKILL.parent
REPO = SKILL.parents[1]
if REPO.name == ".vscode":
    REPO = REPO.parent
ZONE = datetime.timezone(datetime.timedelta(hours=8))
STATES = ("draft", "trusted", "quarantined", "retired")
LEVELS = ("unit", "contract", "integration", "e2e", "nightly")
SKIPPED = "skipped (ui not driven)"
VARIABLE = re.compile(r"\$([A-Za-z_]\w*)|\$\{([A-Za-z_]\w*)\}")
MACHINE_PATH = re.compile(
    r"(?:file:///?|(?<![\w.}/$]))(?:/(?:run/media|home|Users)/|[a-z]:[/\\])", re.I)
COMPARE = {">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt}
MISSING = object()
CAN_PEEK_EXIT = hasattr(os, "waitid") and hasattr(os, "WNOWAIT")
MAX_INTEGER_DIGITS = 640
INTEGER_LIMIT = 10 ** MAX_INTEGER_DIGITS


class CaseTimeout(Exception):
    """The whole-case alarm expired, including time spent evaluating assertions."""


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def has_machine_path(value):
    if isinstance(value, dict):
        return any(has_machine_path(item) for item in value.values())
    if isinstance(value, list):
        return any(has_machine_path(item) for item in value)
    return isinstance(value, str) and MACHINE_PATH.search(value)


def validate(case):
    if not isinstance(case, dict):
        raise ValueError("case must be an object")
    for field in ("name", "domain", "id"):
        if field == "id" and field not in case:
            continue
        if not nonempty(case.get(field)):
            raise ValueError(f"missing or invalid {field}")
    if case.get("level") not in LEVELS:
        raise ValueError(f"level must be one of {LEVELS}")
    if case.get("status") not in STATES:
        raise ValueError(f"status must be one of {STATES}")
    for field in ("requires", "steps", "asserts"):
        if not isinstance(case.get(field), list):
            raise ValueError(f"{field} must be a list")
    if not all(nonempty(item) for item in case["requires"]):
        raise ValueError("requires must list capability names")
    if not isinstance(case.get("params", {}), dict):
        raise ValueError("params must be an object")
    if not isinstance(case.get("metrics", {}), dict):
        raise ValueError("metrics must be an object")
    aliases = set()
    for step in case["steps"]:
        if not isinstance(step, dict) or not nonempty(step.get("do")):
            raise ValueError("each step needs a do verb")
        if "id" in step:
            if not nonempty(step["id"]) or "." in step["id"] or step["id"] in aliases:
                raise ValueError("invalid or duplicate step id")
            aliases.add(step["id"])
    if aliases.intersection(("shell", "ssh", "http", "rpc", "sqlite", "ui")):
        raise ValueError("step id collides with a verb")
    for row in case["asserts"]:
        if (not isinstance(row, dict) or row.get("layer") not in ("api", "sys", "topo", "ui")
                or not nonempty(row.get("expr")) or "expect" not in row):
            raise ValueError("each assertion needs layer (api/sys/topo/ui), expr and expect")
    if not any(row["layer"] != "ui" for row in case["asserts"]):
        raise ValueError("at least one non-ui assertion is required")
    # Check before expansion so placeholders like $DIR/sample remain portable.
    if has_machine_path(case):
        raise ValueError("hardcoded machine path, use an environment variable")


def expand(value, env):
    if isinstance(value, dict):
        return {k: expand(v, env) for k, v in value.items()}
    if isinstance(value, list):
        return [expand(v, env) for v in value]
    if isinstance(value, str):
        return VARIABLE.sub(lambda m: env[m[1] or m[2]], value)
    return value


def lookup(context, expr):
    value = context
    for key in expr.split("."):
        if isinstance(value, dict):
            value = value.get(key, MISSING)
        elif isinstance(value, list) and key.isdecimal() and int(key) < len(value):
            value = value[int(key)]
        else:
            return MISSING
    return value


def matches(got, expect):
    if got is MISSING:
        return False
    if expect == "nonEmpty":
        return got is not None and got not in ("", [], {})
    if isinstance(expect, str):
        if expect.startswith("contains:"):
            return expect[9:] in str(got)
        if expect.startswith("regex:"):
            return bool(re.search(expect[6:], str(got)))
        test = re.fullmatch(r"(>=|<=|>|<)\s*(-?\d+(?:\.\d+)?)", expect)
        if test:
            if isinstance(got, bool):
                return False
            try:
                value, limit = float(got), float(test[2])
                return math.isfinite(value) and math.isfinite(limit) and COMPARE[test[1]](value, limit)
            except (TypeError, ValueError, OverflowError):
                return False
    return got == expect and isinstance(got, bool) == isinstance(expect, bool)


def warn_leftovers(names):
    if not names:
        return
    listing = subprocess.run(["ps", "-eo", "pid=,comm="], text=True, capture_output=True, check=True)
    for line in listing.stdout.splitlines():
        fields = line.split(maxsplit=1)
        if len(fields) == 2 and fields[1] in names:
            print(f"WARN existing process left untouched: {line.strip()}", file=sys.stderr)


def free_port(exclude_ports):
    for _ in range(100):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
            if port not in exclude_ports:
                return port
    raise OSError("could not select a free port outside --exclude-port")


def exited(proc, timeout=0):
    # Keep the leader's PID reserved through the initial SIGKILL, even for a successful shell.
    deadline = time.monotonic() + timeout
    while proc.returncode is None:
        if CAN_PEEK_EXIT:
            if os.waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT):
                return True
        else:
            state = subprocess.check_output(["ps", "-o", "stat=", "-p", str(proc.pid)], timeout=0.5)
            if state.strip().startswith(b"Z"):
                return True
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        time.sleep(min(0.01, remaining))
    return True


def stop_group(proc):
    if proc.returncode is not None:
        return
    deadline = time.monotonic() + 2.5
    with contextlib.suppress(ProcessLookupError):
        os.killpg(proc.pid, signal.SIGTERM)
    if CAN_PEEK_EXIT:
        exited(proc, 0.3)
    else:
        time.sleep(0.3)
    with contextlib.suppress(ProcessLookupError):
        os.killpg(proc.pid, signal.SIGKILL)
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            try:
                if os.waitpid(-proc.pid, os.WNOHANG)[0]:
                    continue
            except ChildProcessError:
                return
            # A live child still holds the group ID and may have missed the first KILL.
            with contextlib.suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGKILL)
        time.sleep(0.02)
    print(f"WARN timed out reaping process group {proc.pid}", file=sys.stderr)


class Resources:
    """Own only groups started in new sessions and a directory created by this run."""
    def __init__(self):
        self.groups = []
        self.work = None
        self.busy = False
        self.pending = None
        if sys.platform.startswith("linux"):
            # Adopt orphaned grandchildren even on nodes whose PID 1 does not reap.
            ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)  # PR_SET_CHILD_SUBREAPER
        atexit.register(self.cleanup_at_exit)
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGALRM):
            signal.signal(sig, self.interrupt)

    def interrupt(self, sig, frame):
        if self.busy:
            if self.pending not in (signal.SIGINT, signal.SIGTERM):
                self.pending = sig
        elif sig == signal.SIGALRM:
            raise CaseTimeout("case timeoutMs exceeded")
        else:
            raise SystemExit(128 + sig)

    @contextlib.contextmanager
    def critical(self, exiting=False):
        # Avoid interruption in the gap between acquiring and registering a resource.
        self.busy = True
        try:
            yield
        finally:
            self.busy = False
            if self.pending:
                sig, self.pending = self.pending, None
                if not exiting:
                    self.interrupt(sig, None)

    def spawn(self, argv, **kwargs):
        with self.critical():
            proc = subprocess.Popen(argv, start_new_session=True, stdin=subprocess.DEVNULL, **kwargs)
            self.groups.append(proc)
            return proc

    def cleanup_at_exit(self):
        # Pending interrupts must not escape the atexit callback.
        with contextlib.suppress(BaseException):
            self.cleanup(exiting=True)

    def cleanup(self, exiting=False):
        with self.critical(exiting):
            while self.groups:
                proc = self.groups.pop()
                try:
                    stop_group(proc)
                except Exception as exc:
                    print(f"WARN could not stop group {proc.pid}: {exc}", file=sys.stderr)
            if self.work is not None:
                work, self.work = self.work, None
                try:
                    try:
                        shutil.rmtree(work)
                    except PermissionError:
                        # copytree preserves read-only directory modes. Repair only our copy.
                        if work.is_symlink():
                            raise
                        work.chmod(0o700)
                        for root, dirs, _ in os.walk(work):
                            for name in dirs:
                                directory = Path(root) / name
                                if not directory.is_symlink():
                                    directory.chmod(0o700)
                        shutil.rmtree(work)
                except FileNotFoundError:
                    pass
                except OSError as exc:
                    print(f"WARN could not remove work directory {work}: {exc}", file=sys.stderr)

    def launch(self, args, env, log_path):
        app = args.launch_app.resolve()
        binary = app / args.app_bin
        if not binary.is_file():
            raise ValueError(f"missing {binary}")
        if app not in binary.resolve().parents:
            raise ValueError("--app-bin must point inside the app directory")
        with self.critical():
            self.work = Path(tempfile.mkdtemp(prefix=f"testcase-app-{os.getpid()}-"))
        work = self.work.resolve()
        if app == work or app in work.parents:
            raise ValueError("app directory must not contain the temporary directory")
        shutil.copytree(app, work, dirs_exist_ok=True)
        port = free_port(args.exclude_port)
        env.update(CASE_PORT=str(port), CASE_BASE_URL=f"http://127.0.0.1:{port}")
        argv = [arg.replace("{port}", str(port)) for arg in args.app_args]
        with log_path.open("wb") as log:
            return self.spawn([f"./{args.app_bin}", *argv], cwd=work,
                              env=env, stdout=log, stderr=subprocess.STDOUT)

    def shell(self, command, env, timeout):
        # A background child inheriting pipes must not keep communicate() blocked.
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            proc = self.spawn(["bash", "-c", command], env=env, stdout=out, stderr=err)
            try:
                if not exited(proc, timeout):
                    raise TimeoutError(f"shell step exceeded {timeout}s")
            finally:
                with self.critical():
                    stop_group(proc)
                    self.groups.remove(proc)
            out.seek(0)
            err.seek(0)
            return {"stdout": out.read().decode(errors="replace"), "stderr": err.read().decode(errors="replace"),
                    "returncode": proc.returncode}


def request(step, timeout, app, env):
    url = step["url"]
    if not url.startswith(("http://", "https://")):
        raise ValueError("url must use http or https")
    headers = dict(step.get("headers", {}))
    method = step.get("method", "GET")
    if step["do"] == "rpc":
        if "json" not in step and "body" not in step:
            step["json"] = {"jsonrpc": "2.0", "id": 1, "method": step["method"], "params": step.get("params", {})}
        method = "POST"
    data = None
    if "json" in step:
        data = json.dumps(step["json"]).encode()
        headers.setdefault("Content-Type", "application/json")
    elif "body" in step:
        data = step["body"].encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + min(timeout, 10)
    while True:
        try:
            response = opener.open(req, timeout=timeout)
            break
        except urllib.error.HTTPError as exc:
            response = exc  # A case may assert an HTTP error status.
            break
        except urllib.error.URLError as exc:
            if (not app or f"{req.type}://{req.host}" != env["CASE_BASE_URL"]
                    or not isinstance(exc.reason, ConnectionRefusedError)
                    or exited(app) or time.monotonic() >= deadline):
                raise
            time.sleep(0.05)
    with response:
        body = response.read().decode(response.headers.get_content_charset() or "utf-8", errors="replace")
        result = {"status": getattr(response, "status", None) or response.code, "body": body}
        with contextlib.suppress(json.JSONDecodeError):
            result["json"] = json.loads(body)
        return result


def query(step, timeout):
    path = Path(step.get("path") or step.get("db") or step.get("database") or "")
    sql = step.get("query") or step.get("sql")
    if not path.is_file() or not nonempty(sql):
        raise ValueError("sqlite needs an existing path and a query")
    uri = path.resolve().as_uri() + "?mode=ro"
    with contextlib.closing(sqlite3.connect(uri, uri=True, timeout=timeout)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.set_authorizer(lambda action, *_: sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_ATTACH else sqlite3.SQLITE_OK)
        deadline = time.monotonic() + timeout
        db.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
        return {"rows": [dict(row) for row in db.execute(sql)]}


def seconds(value):
    duration = float(value)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("timeout must be positive")
    return duration


def execute(case, env, resources, app, context):
    for step in case["steps"]:
        verb = step["do"]
        timeout = seconds(step.get("timeoutS", case.get("timeoutMs", 180000) / 1000))
        if verb == "ui":
            print(SKIPPED)
            continue
        if verb in ("shell", "ssh"):
            # Bash expands parameters itself, including the existing ${NAME:?} guards.
            result = resources.shell(step["command"], env, timeout)
        elif verb in ("http", "rpc"):
            result = request(expand(step, env), timeout, app, env)
        elif verb == "sqlite":
            result = query(expand(step, env), timeout)
        else:
            raise ValueError(f"unsupported verb: {verb}")
        context[verb] = result
        if "id" in step:
            context[step["id"]] = result
        if result.get("returncode"):
            raise ValueError(f"{verb} exited {result['returncode']}: {result['stderr'][-500:]}")
        if app and exited(app):
            raise ValueError("launched app exited, see application log in run directory")


def evaluate(rows, context, env, errors):
    for row in rows:
        if row["layer"] == "ui":
            continue
        try:
            got = lookup(context, row["expr"])
            row["got"] = None if got is MISSING else got
            row["expect"] = expand(row["expect"], env)
            row["pass"] = matches(got, row["expect"])
        except (KeyError, TypeError, ValueError, OverflowError, re.error) as exc:
            errors.append(f"invalid assertion: {exc}")
        if not row["pass"]:
            errors.append(f"{row['layer']} {row['expr']} failed")


def run(case, key, args, env, resources, folder, suffix):
    start = datetime.datetime.now(ZONE)
    timer = time.monotonic_ns()
    rows = []
    for check in case["asserts"]:
        ui = check["layer"] == "ui"
        rows.append({"layer": check["layer"], "expr": check["expr"], "expect": check["expect"],
                     "got": SKIPPED if ui else None, "pass": None if ui else False})
    context, errors = {}, []
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds(case.get("timeoutMs", 180000)) / 1000)
        try:
            app = resources.launch(args, env, folder / f"app{suffix}.log") if args.launch_app else None
            execute(case, env, resources, app, context)
        except CaseTimeout:
            raise
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
        evaluate(rows, context, env, errors)
    except Exception as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        resources.cleanup()
    artifact = folder / f"asserts{suffix}.json"
    artifact.write_text(json.dumps(rows, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    verdict = "red" if errors else "green"
    duration = (time.monotonic_ns() - timer) // 1_000_000
    print(f"{key[0]} {verdict} {artifact}")
    for error in errors:
        print(f"{key[0]}: {error}", file=sys.stderr)
    return {"timestamp": start.isoformat(), "id": key[0], "path": key[1], "verdict": verdict,
            "asserts": artifact.name, "durationMs": duration, "metrics": case_metrics(case, rows), "errors": errors}


NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
LABELLED = re.compile(rf"(?<![\w.-])([A-Za-z_][\w.-]*)\s*[:=]\s*({NUMBER})(?![\w.])")
ROW_COUNT = re.compile(r"(?<![\w.])(\d+)\s*(?:rows?\b|行)")


def numeric_fields(value, key="", output=False):
    """Yield dotted numeric leaves. Parse descriptive text only for asserted output."""
    if isinstance(value, dict):
        for name, item in value.items():
            yield from numeric_fields(item, f"{key}.{name}" if key else name)
    elif isinstance(value, list):
        if output or key.endswith(".rows"):
            yield key + ".count", len(value)
    elif (type(value) is int and abs(value) < INTEGER_LIMIT) or (type(value) is float and math.isfinite(value)):
        yield key, value
    elif isinstance(value, Decimal) and value.is_finite():
        # A snapshot can contain decimal fractions beyond float precision.
        if -1000 <= value.as_tuple().exponent <= value.adjusted() <= 1000:
            yield key, value
    elif isinstance(value, str):
        text = value.strip()
        if re.fullmatch(NUMBER, text):
            with contextlib.suppress(ValueError, InvalidOperation):
                if re.fullmatch(r"[+-]?\d+", text):
                    if len(text.lstrip("+-")) <= MAX_INTEGER_DIGITS:
                        yield key, int(text)
                    return
                number = Decimal(text)
                if not -1000 <= number.as_tuple().exponent <= number.adjusted() <= 1000:
                    return
                # Preserve integer counters without expanding unbounded exponents.
                if 0 <= number.adjusted() < MAX_INTEGER_DIGITS and number == number.to_integral_value():
                    yield key, int(number)
                else:
                    fraction = float(number)
                    yield key, fraction if Decimal(str(fraction)) == number else text
        elif output:
            if text.startswith(("{", "[")):
                with contextlib.suppress(ValueError, RecursionError):
                    yield from numeric_fields(json.loads(text, parse_float=str), key, True)
                    return
            for name, number in LABELLED.findall(text):
                yield from numeric_fields(number, f"{key}.{name}")
            for count in ROW_COUNT.findall(text):
                yield from numeric_fields(count, key + ".rows")


def case_metrics(case, rows):
    metrics = {}
    expressions = {row["expr"] for row in rows}
    for row in rows:
        metrics.update(numeric_fields(row["got"], row["expr"], True))
    for name, number in numeric_fields(case.get("metrics", {})):
        if any(name == expr or name.startswith(expr + ".") for expr in expressions):
            name = "metrics." + name
        while name in metrics:
            name = "metrics." + name
        metrics[name] = number
    return metrics


def cell(value):
    text = escape(str(value), quote=False).replace("\\", "&#92;").replace("|", "&#124;")
    return "<br>".join(text.replace("[", "&#91;").replace(chr(96), "&#96;").splitlines())


def delta(before, after):
    if before is None or after is None:
        return "n/a", "n/a"
    a, b = Decimal(str(before)), Decimal(str(after))
    with localcontext() as ctx:
        # Retain the last decimal place even when the magnitudes differ greatly.
        ctx.prec = max(28, max(a.adjusted(), b.adjusted()) - min(a.as_tuple().exponent, b.as_tuple().exponent) + 2)
        change = b - a
        amount = f"{change:+f}" if change else "0"
        percentage = (f"{change * 100 / a:+.2f}%" if change else "0.00%") if a else "n/a"
        return amount, percentage


def metric_rows(prefix, before, after):
    for name in sorted(before.keys() | after.keys()):
        old, new = before.get(name), after.get(name)
        label = " (added)" if old is None else " (removed)" if new is None else ""
        amount, percent = delta(old, new)
        yield (f"| {prefix}{cell(name)}{label} | {before.get(name, 'n/a')} | {after.get(name, 'n/a')} "
               f"| {amount} | {percent} |")


def comparison(previous, current):
    if previous is None:
        baseline = "First run (baseline), no previous run."
        return baseline, baseline
    old, new = ({(c["id"], c["path"]): c for c in run["cases"]} for run in (previous, current))
    keys = sorted(old.keys() | new.keys())
    ids = Counter(key[0] for key in keys)
    groups = {"New passes": [], "New failures (regressions)": [], "Unchanged": [], "Added cases": [], "Removed cases": []}
    table = ["| Metric | Previous | Current | Δ | Change (%) |", "|---|---:|---:|---:|---:|"]
    table.extend(metric_rows("", {"Total duration (ms)": previous["durationMs"]}, {"Total duration (ms)": current["durationMs"]}))
    table.extend(metric_rows("Run · ", dict(numeric_fields(previous.get("metrics", {}))),
                             dict(numeric_fields(current.get("metrics", {})))))
    for key in keys:
        name = cell(key[0]) if ids[key[0]] == 1 else f"{cell(key[0])} ({cell(key[1])})"
        left, right = old.get(key, {}), new.get(key, {})
        if not left or not right:
            groups["Added cases" if right else "Removed cases"].append(f"{name} ({(left or right)['verdict']})")
        elif left["verdict"] == right["verdict"]:
            groups["Unchanged"].append(f"{name} ({right['verdict']})")
        else:
            groups["New passes" if right["verdict"] == "green" else "New failures (regressions)"].append(name)
        prefix = name + " · "
        table.extend(metric_rows(prefix, {"Duration (ms)": left["durationMs"]} if left else {},
                                 {"Duration (ms)": right["durationMs"]} if right else {}))
        table.extend(metric_rows(prefix, dict(numeric_fields(left.get("metrics", {}))),
                                 dict(numeric_fields(right.get("metrics", {})))))
    lines = [f"Previous {cell(previous['timestamp'])} ({cell(previous['version'])}) → "
             f"Current {cell(current['timestamp'])} ({cell(current['version'])}), "
             f"overall {previous['verdict']} → {current['verdict']}.", ""]
    lines.extend(f"- {label}: {', '.join(names) or 'none'}" for label, names in groups.items())
    amount, percent = delta(previous["durationMs"], current["durationMs"])
    summary = f"Total duration Δ {amount} ms ({percent}) · " + " · ".join(f"{k} {len(v)}" for k, v in groups.items())
    return "\n".join(lines + [""] + table), summary


def render_report(snapshot, folder, diff_text):
    cases = snapshot["cases"]
    passed = sum(c["verdict"] == "green" for c in cases)
    verdict = "✅ Passed" if snapshot["verdict"] == "green" else "❌ Failed"
    ids = Counter(c["id"] for c in cases)
    results, failures = [], []
    skipped = 0
    errors = [cell(error) for error in snapshot.get("errors", [])]
    invocation_errors = len(errors)
    for case in cases:
        name, artifact = cell(case["id"]), case["asserts"]
        if ids[case["id"]] > 1:
            name += f" ({cell(case['path'])})"
        status = "✅ green" if case["verdict"] == "green" else "❌ red"
        results.append(f"| {name} | {status} | {case['durationMs']} ms | [{artifact}]({artifact}) |")
        duplicates = set()
        for row in json.loads((folder / artifact).read_text(encoding="utf-8")):
            if row["pass"] is None:
                skipped += 1
            elif not row["pass"]:
                values = (json.dumps(row[k], ensure_ascii=False) for k in ("got", "expect"))
                got, expect = (cell(v if len(v) <= 240 else v[:239] + "…") for v in values)
                failures.append(f"| {name} | {cell(row['expr'])} | {got} | {expect} |")
                duplicates.add(f"{row['layer']} {row['expr']} failed")
        errors.extend(f"{name} · {cell(error)}" for error in case["errors"] if error not in duplicates)
    lines = ["# Testcase run report", "",
             f"**{verdict} · {passed}/{len(cases)} cases passed · Total duration {snapshot['durationMs']} ms.**", "",
             "## 1. Summary", "", "| Check | Result |", "|---|---:|"]
    if cases:
        lines.extend([f"| Cases passed | {'✅' if passed else '⚠️'} {passed} |",
                      f"| Cases failed | {'❌' if len(cases) > passed else '✅'} {len(cases) - passed} |"])
    else:
        lines.append("| Cases executed | ⚠️ 0 |")
    if invocation_errors:
        lines.append(f"| Run errors | ❌ {invocation_errors} |")
    if skipped:
        lines.append(f"| UI assertions skipped | ⚠️ {skipped} |")
    lines.extend(["", "## 2. Case results", "", "| case | verdict | duration | asserts |", "|---|---|---:|---|", *results,
                  "", "## 3. Comparison with previous run", "", diff_text, "", "## 4. Assertion details", ""])
    if failures:
        lines.extend(["| case | expr | got | expect |", "|---|---|---:|---:|", *failures])
        if errors:
            lines.append("")
    if not failures and not errors:
        lines.append("No failed assertions.")
    lines.extend(f"- ❌ {error}" for error in errors)
    lines.extend(["", "## 5. Artifacts and run details", "", f"- Version {cell(snapshot['version'])}",
                  f"- Started (UTC+8) {cell(snapshot['timestamp'])}", f"- Run directory {cell(folder)}",
                  "- [snapshot.json](snapshot.json) · [report.md](report.md)", ""])
    return "\n".join(lines)


def load_history(path):
    results = defaultdict(list)
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            for i, line in enumerate(stream, 1):
                try:
                    entry = json.loads(line)
                    if isinstance(entry, dict) and set(entry) == {"run"}:
                        continue
                    results[entry["case_id"], entry["path"]].append(entry["verdict"])
                except (ValueError, KeyError, TypeError):
                    raise ValueError(f"invalid history at {path}:{i}") from None
    return results


def promote_draft(path, case, original):
    updated = dict(case, status="trusted")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
    try:
        temp.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.is_symlink() or path.read_bytes() != original:
            raise ValueError(f"{path}: changed or linked case, refusing promotion")
        temp.replace(path)
        case["status"] = updated["status"]
    finally:
        temp.unlink(missing_ok=True)


def lifecycle(verdicts, case, path, original, promote):
    greens = 0
    for verdict in reversed(verdicts):
        if verdict != "green":
            break
        greens += 1
    notes = [f"consecutive_green={greens}"]
    if verdicts[-10:].count("red") >= 2:
        notes.append("suggest quarantined")
    if greens >= 3 and case["status"] == "draft":
        if promote:
            promote_draft(path, case, original)
            notes.append("promoted to trusted")
        else:
            notes.append("eligible for trusted")
    return " ".join(notes)


def read_snapshot(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
        stamp = datetime.datetime.fromisoformat(data["timestamp"])
        if stamp.tzinfo is None or not nonempty(data["version"]) or not isinstance(data["cases"], list):
            raise ValueError
        for item in (data, *data["cases"]):
            if item["verdict"] not in ("red", "green") or type(item["durationMs"]) is not int:
                raise ValueError
            if not isinstance(item.get("metrics", {}), dict):
                raise ValueError
            if item is not data and not (nonempty(item["id"]) and nonempty(item["path"])):
                raise ValueError
        if len({(case["id"], case["path"]) for case in data["cases"]}) != len(data["cases"]):
            raise ValueError
    except (TypeError, KeyError, ValueError, InvalidOperation, RecursionError):
        raise ValueError(f"invalid snapshot: {path}") from None
    return stamp, data


def recent_snapshots(root, before=None):
    for path in root.glob("*/snapshot.json"):
        try:
            stamp, data = read_snapshot(path)
        except (OSError, ValueError) as exc:
            print(f"WARN skipping {path}: {exc}", file=sys.stderr)
            continue
        if before is None or stamp < before:
            yield stamp, path, data


def predecessor(root, stamp):
    latest = max(recent_snapshots(root, stamp), default=None)
    return latest[2] if latest else None


def diff_runs(args):
    paths = [(path / "snapshot.json" if path.is_dir() else path).resolve() for path in args.diff]
    if not paths:
        latest = heapq.nlargest(2, recent_snapshots(args.runs_dir))
        if not latest:
            raise ValueError(f"no snapshots under {args.runs_dir}")
        current = latest[0][2]
        previous = latest[1][2] if len(latest) > 1 else None
    else:
        stamp, current = read_snapshot(paths[-1])
        previous = read_snapshot(paths[0])[1] if len(paths) == 2 else predecessor(paths[0].parent.parent, stamp)
    print(comparison(previous, current)[0])


def archive(folder, snapshot, history):
    previous = predecessor(folder.parent, datetime.datetime.fromisoformat(snapshot["timestamp"]))
    diff, summary = comparison(previous, snapshot)
    report = folder / "report.md"
    report.write_text(render_report(snapshot, folder, diff), encoding="utf-8")
    # Publish only complete snapshots to concurrent readers.
    path = folder / "snapshot.json"
    temp = folder / "snapshot.tmp"
    temp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)
    index = {k: snapshot[k] for k in ("timestamp", "version", "verdict", "durationMs")}
    index.update(report=str(report), snapshot=str(path))
    # Index the invocation on its first case, preserving one history line per case.
    entries = []
    for item in snapshot["cases"]:
        entry = {k: item[k] for k in ("timestamp", "path", "verdict", "durationMs", "errors")}
        entry.update(version=snapshot["version"], case_id=item["id"], asserts=str(folder / item["asserts"]))
        entries.append(entry)
    if not entries:
        entries.append({})
    entries[0]["run"] = index
    payload = "".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries).encode("utf-8")
    previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
    try:
        with history.open("ab", buffering=0) as stream:
            if stream.write(payload) != len(payload):
                raise OSError(f"short history write: {history}")
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
    print(summary)
    print(f"report: {report}")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="list cases, history and coverage by domain")
    mode.add_argument("--validate", nargs="*", type=Path, metavar="PATH", help="check files or all cases without running")
    mode.add_argument("--run", nargs="?", const="", metavar="PATH", help="execute a file or use a selector below")
    mode.add_argument("--diff", nargs="*", type=Path, metavar="PATH",
                      help="compare [PREV] [CURR] folders or snapshots (default: latest two)")
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument("--all", action="store_true", help="run all cases, including retired")
    selector.add_argument("--trusted", action="store_true", help="run only trusted cases")
    selector.add_argument("--domain", help="run all cases in this domain")
    parser.add_argument("--cases-dir", type=Path, default=SKILL / "scenarios", help="case root (default: scenarios)")
    parser.add_argument("--runs-dir", type=Path, default=REPO / "runs/testcase",
                        help="history and artifacts root (default: project root/runs/testcase)")
    parser.add_argument("--param", action="append", default=[], metavar="K=V", help="override an environment value (repeatable)")
    parser.add_argument("--version", help="record this version instead of repository HEAD")
    parser.add_argument("--watch-process", action="append", default=[], metavar="NAME",
                        help="warn about existing processes by name without stopping them (repeatable)")
    parser.add_argument("--launch-app", type=Path, metavar="APP_DIR",
                        help="copy APP_DIR and start --app-bin in isolation for each case")
    parser.add_argument("--app-bin", type=Path, help="executable relative to APP_DIR (required with --launch-app)")
    parser.add_argument("--app-args", help="shell-quoted arguments with {port} substitution (default: --port {port})")
    parser.add_argument("--exclude-port", type=int, action="append", default=[], metavar="N",
                        help="avoid this port when launching the app (repeatable)")
    parser.add_argument("--dry-run", action="store_true", help="preview --run requirements and steps without execution")
    parser.add_argument("--promote", nargs="?", const="", metavar="PATH",
                        help="promote eligible drafts after --run, or provide a path to use existing history")
    args = parser.parse_args()
    if args.version is not None and not nonempty(args.version):
        parser.error("--version must not be blank")
    if args.launch_app:
        if not args.app_bin or args.app_bin.is_absolute() or ".." in args.app_bin.parts or not args.app_bin.name:
            parser.error("--launch-app requires --app-bin relative to APP_DIR without '..'")
        if any(not 1 <= port <= 65535 for port in args.exclude_port):
            parser.error("--exclude-port must be between 1 and 65535")
        try:
            args.app_args = shlex.split(args.app_args if args.app_args is not None else "--port {port}")
        except ValueError as exc:
            parser.error(f"invalid --app-args: {exc}")
    elif args.app_bin or args.app_args is not None or args.exclude_port:
        parser.error("--app-bin, --app-args and --exclude-port need --launch-app")
    selected = args.all or args.trusted or args.domain is not None
    if args.run is not None:
        if bool(args.run) == selected or args.promote or (args.dry_run and args.promote is not None):
            parser.error("use --run PATH or --run with one selector and optionally --promote or --dry-run")
    elif selected or args.dry_run or args.launch_app or args.watch_process or args.param or args.version:
        parser.error("execution options need --run")
    elif args.list or args.validate is not None or args.diff is not None:
        if args.diff and len(args.diff) > 2:
            parser.error("--diff accepts at most two paths")
        if args.promote is not None:
            parser.error("--promote cannot modify cases in read-only mode")
    elif not args.promote:
        parser.error("choose --list, --validate, --run, --diff or --promote PATH")
    args.cases_dir = args.cases_dir.resolve()
    args.runs_dir = args.runs_dir.resolve()
    return args


def select_cases(args, errors):
    files = args.validate or ([Path(args.run or args.promote)] if args.run or args.promote else [])
    if files:
        paths = [p if p.is_absolute() or p.exists() else args.cases_dir / p for p in files]
        paths.sort(key=Path.is_symlink)
    else:
        paths = sorted(args.cases_dir.rglob("*.case.json"), key=lambda p: (p.is_symlink(), p))
    selected = []
    seen = set()
    for path in paths:
        try:
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            original = path.read_bytes()
            case = json.loads(original)
            validate(case)
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append(f"{path}: {exc}")
            print(errors[-1], file=sys.stderr)
            continue
        domain = case["domain"]
        if args.trusted and case["status"] != "trusted" or args.domain is not None and args.domain != domain:
            continue
        selected.append((path, case, original))
    if args.validate is not None:
        print(f"Validated {len(selected)}/{len(selected) + len(errors)} cases")
    if not selected and not errors:
        raise ValueError(f"no matching cases under {args.cases_dir}")
    return selected


def show_lifecycle(results, key, path, case, original, promote):
    note = lifecycle(results[key], case, path, original, promote)
    print(case["domain"], key[0], case["status"], note, key[1])


def process_cases(args, env, results, cases, errors, folder=None):
    selected = select_cases(args, errors)
    if args.validate is not None:
        return
    if folder and selected:
        warn_leftovers(args.watch_process)
        resources = Resources()
    counts = Counter()
    pending = []
    for index, (path, case, original) in enumerate(selected, 1):
        domain = case["domain"]
        counts[domain] += 1
        key = case.get("id", path.stem), os.path.relpath(path.resolve(), args.cases_dir)
        if args.dry_run:
            print(f"{key[1]} requires={case['requires']} steps={case['steps']}")
            continue
        if folder:
            slug = re.sub(r"[^A-Za-z0-9_.-]", "_", key[0])[:80]
            suffix = f"-{index}-{slug}" if len(selected) > 1 else ""
            run_case = case
            if isinstance(case.get("metrics"), dict):
                run_case = dict(case, metrics=json.loads(original, parse_float=str)["metrics"])
            result = run(run_case, key, args, env.copy(), resources, folder, suffix)
            cases.append(result)
            if args.promote is not None:
                pending.append((key, path, case, original))
                continue
            results[key].append(result["verdict"])
        show_lifecycle(results, key, path, case, original, args.promote is not None)
    if args.list:
        print("Coverage by domain:", ", ".join(f"{d}={n}" for d, n in sorted(counts.items())))
    return pending


def main():
    args = parse_args()
    if args.diff is not None:
        diff_runs(args)
        return 0
    env = os.environ.copy()
    for param in args.param:
        key, sep, value = param.partition("=")
        if not sep or not re.fullmatch(r"[A-Za-z_]\w*", key):
            raise ValueError(f"expected --param K=V, got {param!r}")
        env[key] = value
    history = args.runs_dir / "testcase-history.jsonl"
    results = {} if args.validate is not None or args.dry_run else load_history(history)
    cases, errors = [], []
    if args.run is None or args.dry_run:
        process_cases(args, env, results, cases, errors)
        return int(bool(errors))
    start = datetime.datetime.now(ZONE)
    timer = time.monotonic_ns()
    args.version = args.version or subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    args.runs_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"testcase-{start:%Y%m%d-%H%M%S}-{os.getpid()}-"
    folder = Path(tempfile.mkdtemp(prefix=prefix, dir=args.runs_dir))
    try:
        pending = process_cases(args, env, results, cases, errors, folder)
    except (Exception, SystemExit, KeyboardInterrupt) as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
        raise
    finally:
        failed = bool(errors) or any(case["verdict"] == "red" for case in cases)
        snapshot = {"timestamp": start.isoformat(timespec="microseconds"), "version": args.version,
                    "durationMs": (time.monotonic_ns() - timer) // 1_000_000, "verdict": "red" if failed else "green",
                    "metrics": {}, "cases": cases, "errors": errors}
        archive(folder, snapshot, history)
    if pending:
        results = load_history(history)
        for key, path, case, original in pending:
            show_lifecycle(results, key, path, case, original, True)
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"run-case: {exc}", file=sys.stderr)
        sys.exit(2)
