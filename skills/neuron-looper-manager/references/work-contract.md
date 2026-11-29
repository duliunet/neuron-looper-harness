# neuron-looper-manager — moved from SKILL.md (§3)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 3. Work contract (one subagent per user-named issue)

Work starts on exactly one trigger: **the user names an issue** — the `run <iid>` form, or a reply to a tick report's 「待你点名」 list. The tick never starts work on its own.
When named, spawn **one background subagent per issue**, with this prompt:

```
【开工 <MM-DD HH:MM>】#<iid> <title> — 请先用 Skill 工具显式调入 /<prefix>-looper-milestone, 再按其阶段链处理。
- 来源: note <id> (<author>) · 标签
- 要点: <one to five lines, plain words>
- 关联: <related issues / mother spec path>
- 认领: 仓 + 目录 + 端口段 = <claim>
- 回写: 在 <inbox spec> 收件表「认领」列写 <claim> 与开工时间
- 交付: 修完推 fix 分支、不合 dev, 把各仓分支名 + commit 回报主线程; 主线程复审 (§3.2) 通过后再合 dev; 工单评论与标签由主线程发
```

- The first line is mandatory and self-contained: without it the subagent hand-rolls the work.
- One issue = one subagent. Never bundle several issues into one prompt — the milestone's gates
  are per slice, and a bundled run reports one verdict for several claims.
- Claims must not overlap: two subagents touching the same repo get separate worktrees; ports are
  split by range. Record the claim in the inbox before spawning.
- The subagent reports back with receipts (`harness✓ / ✗ 未调入`) and its change ledger; the main
  thread re-verifies the key numbers itself instead of trusting the green.

### 3.1 What a named issue becomes

| Issue kind | What the naming produces |
|---|---|
| Engineering / plugin / framework wiring | one subagent, the milestone's normal chain (spec → discuss → construct) |
| App-data parsing (needs a real machine) | one subagent; its prompt names the machine state required, and that check is a Gate 2 item — never assumed |
| Design-level (packaging split, protocol change, shared contract) | **hold dispatch**: write the `⏳` row, return a spec draft, let the user rule first |
| Out-of-domain (another team's repo, frontend-only, external library owner) | hold dispatch; log it in the inbox and say so in the report |
| Sensitive wording (restore/decrypt/credential-export specifics) | summarize in forensic-engineering terms in the prompt; the original text stays in the issue |

### 3.2 Main-thread review of every subagent delivery

Every fix a subagent hands back gets one `code-review` on the main thread before it merges or the
issue is written back. The subagent's own gates do not replace it (standing rule).

```
subagent delivers fix branch + commits ──→ main thread reviews (no second subagent)
        ├─ pass ──→ main thread merges to dev (or tells the same subagent to) ──→ verifies, comments, labels
        └─ fail ──→ numbered findings back into the SAME subagent session (continue by sessionID, never respawn) ──→ re-review
```

- Enter `/<prefix>-looper-milestone` first, then review the diff against the merge base on
  every touched repo; rebuild and rerun the touched unit tests yourself instead of trusting
  the reported green.
- Review dimensions — each finding names its dimension and a code coordinate:

| Dimension | What to check |
|---|---|
| Performance | work inside loops, repeated scans / searches, timeouts sized against the whole call chain |
| Elegance | duplicated blocks, dead branches, names that say what they do |
| Compliance | project rules and spec wording, out-of-domain repos on ticket branches only, nothing in comments that is not in committed code |
| Backward compatibility | return contracts and error codes callers rely on, shared constants or helpers other modules use |
| Robustness | early returns that skip later paths, error swallowing, string-matched errors, unbounded waits |
| Code style | matches surrounding code: comment density, naming, constants instead of literals, tests for new branches |

- A finding that changes product behavior or a shared contract is a design question → one
  question panel to the user, not a silent pick.
- Record the verdict and finding count in the inbox spec row; only a passed review unlocks
  the issue comment and the awaiting-verification label.
