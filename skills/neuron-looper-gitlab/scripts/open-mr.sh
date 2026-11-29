#!/usr/bin/env bash
# open-mr.sh — 开 MR 的唯一入口: 没工单不许开, 开完回查工单关联。
#
# 用法: open-mr.sh <mr_project> <source> <target> <issue> <desc_file> [title] [--dry-run]
#   <mr_project> 项目 id 或 URL 编码路径 (如 22 或 <group>%2F<repo>)
#   <issue>      工单 URL / "6#123" / "123" (纯数字需在 <issue_project> 环境中, 见 GL_ISSUE_PROJECT)
#   退出码: 0 成功且关联已验证 / 2 缺工单 / 3 MR 已建但关联未验证 / 4 API 失败
#
# 只调用 GitLab API; 不 push 代码 (推分支用 git)。凭据: <workspace>/.vscode/.env 的 GITLAB_TOKEN + GL_API (脚本不带默认主机)。
set -u

usage() {
	echo "usage: open-mr.sh <mr_project> <source> <target> <issue> <desc_file> [title] [--dry-run]" >&2
	exit 2
}

[ $# -ge 5 ] || usage
mr_project=$1
source_branch=$2
target_branch=$3
issue_ref=$4
desc_file=$5
shift 5
title=""
dry_run=0
for arg in "$@"; do
	case "$arg" in
	--dry-run) dry_run=1 ;;
	*) title=$arg ;;
	esac
done

[ -f "$desc_file" ] || { echo "desc file not found: $desc_file" >&2; exit 2; }

# ---- 凭据 (本仓不写死任何主机; GL_API 由环境变量或 <workspace>/.vscode/.env 提供) ----
if [ -z "${GL_API:-}" ] || [ -z "${GITLAB_TOKEN:-}" ]; then
	dir=$PWD
	while [ "$dir" != "/" ]; do
		if [ -f "$dir/.vscode/.env" ]; then
			set -a
			# shellcheck disable=SC1091
			. "$dir/.vscode/.env"
			set +a
			break
		fi
		dir=$(dirname "$dir")
	done
fi
[ -n "${GITLAB_TOKEN:-}" ] || { echo "NO_TOKEN: set GITLAB_TOKEN in <workspace>/.vscode/.env" >&2; exit 2; }
[ -n "${GL_API:-}" ] || { echo "NO_API: set GL_API (e.g. https://<gitlab-host>/api/v4) in <workspace>/.vscode/.env; this repo carries no default host" >&2; exit 2; }
GL_API=${GL_API%/}

api() {
	local method=$1 path=$2
	shift 2
	env -u http_proxy -u https_proxy -u all_proxy curl -sk -m 60 -X "$method" \
		-H "PRIVATE-TOKEN: $GITLAB_TOKEN" "$@" "$GL_API/$path"
}

# ---- 工单 ----
if [ -z "${issue_ref// }" ]; then
	echo "BLOCKED: 没有工单引用。MR 必须挂工单 (§5.3c): 先找单, 否则建一张指派给自己的单。" >&2
	exit 2
fi
case "$issue_ref" in
*"/issues/"*)
	# whole path after the host (group/sub/repo); no match → empty → BLOCKED below
	issue_project=$(printf '%s' "$issue_ref" | sed -nE 's#^https?://[^/]+/(.+)/-/issues/([0-9]+).*$#\1#p')
	issue_iid=$(printf '%s' "$issue_ref" | sed -E 's#^.*/issues/([0-9]+).*$#\1#')
	;;
*"#"*)
	issue_project=${issue_ref%%#*}
	issue_iid=${issue_ref##*#}
	;;
*)
	issue_project=${GL_ISSUE_PROJECT:-6}
	issue_iid=$issue_ref
	;;
esac
if [ -z "$issue_project" ] || ! printf '%s' "$issue_iid" | grep -qE '^[0-9]+$'; then
	echo "BLOCKED: 工单引用解析不出项目或 iid: $issue_ref" >&2
	exit 2
fi
issue_project_enc=$(printf '%s' "$issue_project" | sed 's#/#%2F#g')
issue_info=$(api GET "projects/$issue_project_enc/issues/$issue_iid")
issue_url=$(printf '%s' "$issue_info" | python3 -c 'import sys,json;print(json.load(sys.stdin).get("web_url",""))' 2>/dev/null)
[ -n "$issue_url" ] || { echo "BLOCKED: 读不到工单 $issue_project#$issue_iid (权限或编号错)" >&2; exit 2; }

# ---- 描述: 保证带工单链接 ----
if grep -qF "$issue_url" "$desc_file"; then
	body=$(cat "$desc_file")
else
	body=$(printf 'Related to %s\n\n%s' "$issue_url" "$(cat "$desc_file")")
fi
if [ -z "$title" ]; then
	title=$(printf '%s' "$body" | sed -n 's/^# //p' | head -1)
fi
[ -n "$title" ] || title="MR for $source_branch -> $target_branch"

if [ "$dry_run" -eq 1 ]; then
	printf 'project=%s\nsource=%s\ntarget=%s\nissue=%s\ntitle=%s\n--- description ---\n%s\n' \
		"$mr_project" "$source_branch" "$target_branch" "$issue_url" "$title" "$body"
	exit 0
fi

# ---- 建 MR ----
created=$(api POST "projects/$mr_project/merge_requests" \
	--data-urlencode "source_branch=$source_branch" \
	--data-urlencode "target_branch=$target_branch" \
	--data-urlencode "title=$title" \
	--data-urlencode "description=$body" \
	--data-urlencode "remove_source_branch=false")
mr_url=$(printf '%s' "$created" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d.get("web_url","") if isinstance(d,dict) else "")' 2>/dev/null)
mr_iid=$(printf '%s' "$created" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d.get("iid","") if isinstance(d,dict) else "")' 2>/dev/null)
if [ -z "$mr_url" ]; then
	echo "API_FAILED: $created" >&2
	exit 4
fi
echo "MR: $mr_url"

# ---- 回查关联 ----
related=$(api GET "projects/$issue_project_enc/issues/$issue_iid/related_merge_requests")
verified=$(printf '%s' "$related" | python3 -c '
import sys,json
try:
    d=json.load(sys.stdin)
except Exception:
    print("no"); raise SystemExit
if not isinstance(d,list): print("no"); raise SystemExit
iid=sys.argv[1]
print("yes" if any(str(m.get("iid"))==str(iid) for m in d) else "no")
' "$mr_iid" 2>/dev/null)
if [ "$verified" = "yes" ]; then
	echo "ISSUE_LINK: OK $issue_url"
	exit 0
fi
echo "ISSUE_LINK: UNVERIFIED (MR 已建, 请在工单侧确认 Related merge requests; 端点 related_merge_requests 可能不可用)" >&2
exit 3
