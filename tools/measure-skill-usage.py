#!/usr/bin/env python3
"""Measure how you actually use Claude Code skills, from ~/.claude/history.jsonl.

history.jsonl holds every prompt you typed (all projects, never pruned):
display, pastedContents, project, sessionId, timestamp. It has NO assistant
side, so it answers "what did I type, when, in which session" — nothing else.

    python3 tools/measure-skill-usage.py            # whole history
    python3 tools/measure-skill-usage.py 2026-06-01  # since a date

Reports: commands by month, chained-command prompts, how often each command
carried pasted text, and consecutive-command transitions split by whether they
happened in the same session or across sessions.
"""
import collections, datetime as dt, json, os, re, sys

SINCE = dt.datetime.fromisoformat(sys.argv[1]).timestamp() * 1000 if len(sys.argv) > 1 else 0
# Old unprefixed names some plugin versions registered; fold them into today's names.
ALIAS = {
    '/brainstorming': '/superpowers:brainstorming',
    '/receiving-code-review': '/superpowers:receiving-code-review',
    '/requesting-code-review': '/superpowers:requesting-code-review',
    '/systematic-debugging': '/superpowers:systematic-debugging',
    '/writing-plans': '/superpowers:writing-plans',
    '/executing-plans': '/superpowers:executing-plans',
    '/subagent-driven-development': '/superpowers:subagent-driven-development',
    '/finishing-a-development-branch': '/superpowers:finishing-a-development-branch',
    '/review-pr': '/pr-review-toolkit:review-pr',
}
# CLI housekeeping, not workflow.
SKIP = {'/usage', '/compact', '/model', '/rename', '/effort', '/login', '/resume', '/context', '/mcp',
        '/clear', '/config', '/btw', '/exit', '/help', '/status', '/cost', '/permissions', '/plugin',
        '/agents', '/doctor', '/init', '/memory', '/hooks', '/output-style', '/reload-plugins', '/tasks',
        '/skills', '/stats', '/export', '/statusline', '/ide', '/fast', '/add-dir', '/release-notes'}
TOKEN = re.compile(r'^/[A-Za-z][\w:.-]*$')


def chain(display):
    """Leading run of /slash tokens — each one is a separate skill Claude Code loads, in order."""
    out = []
    for t in display.split():
        if TOKEN.match(t):
            out.append(ALIAS.get(t, t))
        else:
            break
    return out


recs = []
with open(os.path.expanduser('~/.claude/history.jsonl')) as fh:
    for line in fh:
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get('timestamp', 0) >= SINCE:
            recs.append(r)
recs.sort(key=lambda r: r['timestamp'])
month = lambda r: dt.datetime.fromtimestamp(r['timestamp'] / 1000).strftime('%Y-%m')
months = sorted({month(r) for r in recs})

# A. commands by month
mx = collections.defaultdict(collections.Counter)
for r in recs:
    for c in chain(r.get('display', '')):
        if c not in SKIP:
            mx[c][month(r)] += 1
print('A. workflow commands by month (a command counts once per prompt it appears in)')
print(f"{'command':46s}" + ''.join(f'{m[2:]:>7s}' for m in months) + '  total')
for c in sorted(mx, key=lambda c: -sum(mx[c].values()))[:20]:
    print(f'{c:46s}' + ''.join(f'{mx[c][m]:>7d}' for m in months) + f'  {sum(mx[c].values()):5d}')

# B. chains
ch = collections.Counter(' '.join(chain(r.get('display', ''))) for r in recs if len(chain(r.get('display', ''))) >= 2)
print('\nB. chained-command prompts (top 12)')
for k, v in ch.most_common(12):
    print(f'{v:5d}  {k}')
print('prompts with a chain:', sum(ch.values()), '/ slash prompts:', sum(1 for r in recs if chain(r.get('display', ''))))

# C. pasted content
pc = collections.defaultdict(lambda: [0, 0])
for r in recs:
    cs = chain(r.get('display', ''))
    if not cs or cs[0] in SKIP:
        continue
    pc[cs[0]][0] += 1
    pc[cs[0]][1] += bool(r.get('pastedContents'))
print('\nC. share of prompts that carried pasted content')
for c in sorted(pc, key=lambda c: -pc[c][0])[:12]:
    n, p = pc[c]
    print(f'{c:46s} {p:4d}/{n:<4d} = {100 * p // n:3d}%')

# D. transitions, same- vs cross-session
pairs, prev = collections.Counter(), None
for r in recs:
    cs = [c for c in chain(r.get('display', '')) if c not in SKIP]
    if not cs:
        continue
    cur = (cs[0], r.get('sessionId'))
    if prev and prev[0] != cur[0]:
        pairs[(prev[0], cur[0], 'same-session' if prev[1] == cur[1] else 'CROSS-session')] += 1
    prev = cur
print('\nD. consecutive workflow-command transitions (top 20)')
for (a, b, kind), v in pairs.most_common(20):
    print(f'{v:4d}  {a} -> {b}   [{kind}]')

sess = collections.Counter(month(r) for r in {r['sessionId']: r for r in recs if r.get('sessionId')}.values())
print('\nE. distinct sessions per month:', dict(sorted(sess.items())))
