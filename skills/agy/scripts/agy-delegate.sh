#!/usr/bin/env bash
set -euo pipefail

case "$#:${1:-}" in
  1:review)
    minutes=15
    mode=()
    review_settings='"agentMode":"",'
    review_denials='"write_file(*)",'
    ;;
  1:edit)
    minutes=30
    mode=(--mode accept-edits --sandbox)
    review_settings=''
    review_denials=''
    ;;
  *) printf 'Usage: %s review|edit < brief\n' "$0" >&2; exit 2 ;;
esac

if ! command -v jq >/dev/null 2>&1; then
  printf 'Error: jq is required to validate AGY results. Install jq and add it to PATH.\n' >&2
  exit 127
fi

settings="{${review_settings}
  \"allowNonWorkspaceAccess\":false,
  \"toolPermission\":\"request-review\",
  \"permissions\":{\"deny\":[${review_denials}\"command(*)\",\"mcp(*)\",\"read_url(*)\",\"execute_url(*)\"]}
}"

result_dir=$(mktemp -d)
trap 'rm -rf -- "$result_dir"' EXIT

# Keep a wall-clock limit if AGY hangs during startup or shutdown.
agy_status=0
timeout --verbose --kill-after=10s "$((minutes + 2))m" agy \
  --model gemini-4-neon-high --effort high --print-timeout "${minutes}m" \
  --disable-slash-commands --output-format json --settings "$settings" "${mode[@]}" \
  > "$result_dir/stdout" 2> "$result_dir/stderr" || agy_status=$?

cat -- "$result_dir/stderr" >&2
if (( agy_status != 0 )); then
  jq -r 'objects | .error | strings | select(test("\\S"))' \
    "$result_dir/stdout" >&2 2>/dev/null || true
  printf 'AGY exited with status %d\n' "$agy_status" >&2
  exit "$agy_status"
fi
if [[ -s "$result_dir/stderr" ]]; then
  printf 'AGY emitted diagnostics; treating the run as incomplete\n' >&2
  exit 1
fi

jq -ers '
  if length != 1 or (.[0] | type) != "object"
  then error("Expected one AGY result object") else .[0] end
  | if .finished_reason == "print_timeout" then error("AGY timed out")
    elif has("denied_actions") and ((.denied_actions | type) != "array")
    then error("Invalid AGY denied_actions")
    elif (.denied_actions // [] | length) > 0 then error("AGY tool denied: \(.denied_actions)")
    elif .status != "SUCCESS" then error(.error // "AGY run failed")
    elif (.response | type == "string" and test("\\S")) then .response
    else error("AGY returned no response")
    end
' "$result_dir/stdout"
