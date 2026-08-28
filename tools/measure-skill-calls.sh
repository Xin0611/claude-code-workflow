#!/usr/bin/env bash
# What skills Claude itself invoked, from the session transcripts under
# ~/.claude/projects/<project>/<session>.jsonl (both sides of the conversation,
# including tool calls; pruned after cleanupPeriodDays, default 30, by file mtime).
#
#   tools/measure-skill-calls.sh            # all projects
#   tools/measure-skill-calls.sh <project>  # one ~/.claude/projects/<dir>
#
# Only top-level sessions are scanned; subagent transcripts live one level
# down in <session>/subagents/ and are reported separately at the end.
set -uo pipefail
root=~/.claude/projects
files=$(ls "$root"/${1:-*}/*.jsonl 2>/dev/null)
[ -z "$files" ] && { echo "no transcripts under $root/${1:-*}"; exit 1; }
pat='"name":"Skill","input":{"skill":"[^"]*"'
name() { sed 's/.*"skill":"//;s/"$//'; }

echo "== Skill invocations by Claude (top-level sessions)"
grep -oh "$pat" $files | name | sort | uniq -c | sort -rn
echo "total: $(grep -oh "$pat" $files | wc -l)  sessions with >=1: $(grep -l "$pat" $files | wc -l) / $(echo "$files" | wc -w)"

echo; echo "== skill -> skill transitions (consecutive distinct invocations within a session)"
for f in $files; do
  grep -o "$pat" "$f" | name | uniq | awk 'NR>1{print prev" -> "$0} {prev=$0}'
done | sort | uniq -c | sort -rn | head -25

echo; echo "== per-session sequence, oldest first"
for f in $(ls -tr $files); do
  seq=$(grep -o "$pat" "$f" | name | uniq | tr '\n' '>' | sed 's/>$//')
  [ -z "$seq" ] && continue
  title=$(grep -o '"type":"ai-title","aiTitle":"[^"]*"' "$f" | tail -1 | sed 's/.*"aiTitle":"//;s/"$//')
  printf '%s  %-50.50s  %s\n' "$(date -r "$f" +%Y-%m-%d)" "$title" "${seq:0:160}"
done

echo; echo "== skills invoked inside subagents"
grep -oh "$pat" "$root"/${1:-*}/*/subagents/*.jsonl 2>/dev/null | name | sort | uniq -c | sort -rn | head -12
