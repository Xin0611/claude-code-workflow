# claude-code-workflow

The Claude Code workflow I actually run — reconstructed on 2026-08-28 from my own
session history (about 9,400 prompts since February 2026), not from memory — together
with the full text of every skill it depends on.

It is a two-session, two-role loop. One session **builds** and holds all the context;
a second session with an **empty** context **reviews**. The review text moves between
them by pasting, and every paste is prefixed with the skills that tell Claude how to
treat it.

```
      REVIEWER session (fresh context)                    BUILDER session
 ┌───────────────────────────────────────────┐   ┌─────────────────────────────────────────┐
 │ code:  /superpowers:requesting-code-review │   │ brainstorming → writing-plans           │
 │        /pr-review-toolkit:review-pr        │   │   → human reads the plan                │
 │        review pr <N>                       │   │   → subagent-driven-development         │
 │ docs:  /calibrate-critique                 │   │   → finishing-a-development-branch      │
 │        /synthesize-review  <pasted doc>    │   │ bugs: systematic-debugging              │
 │ …critique, post, STOP                      │   │ every claim: counterfactual-before-claim│
 └───────────────┬───────────────────────────┘   └───────────────────┬─────────────────────┘
                 │ paste the review into the builder                  │
                 ▼                                                    │
   /evaluate-pushback /counterfactual-before-claim <review>           │
   /superpowers:receiving-code-review /evaluate-pushback              │
        /counterfactual-before-claim <review>      → fix → push → next round ──┘
```

**[WORKFLOW.md](WORKFLOW.md)** is the detailed version: each loop step by step, the
operating rules behind them, how the usage was measured, and how it evolved.

## What is in here

| Path | What |
|---|---|
| `WORKFLOW.md` | The workflow, in detail |
| `skills/` | The seven skills I wrote for it — verbatim copies of `~/.claude/skills/<name>/SKILL.md` |
| `vendored/superpowers/` | The [superpowers](https://github.com/obra/superpowers) plugin's skills (v6.3.0, MIT) — unmodified snapshot so the workflow can be read end to end |
| `vendored/pr-review-toolkit/` | Anthropic's pr-review-toolkit plugin — the `review-pr` command and its six agents (Apache-2.0), unmodified |
| `tools/` | The two scripts that produced the numbers in `WORKFLOW.md`; run them on your own machine to see your workflow |

## Using it

1. Install the two plugins from the official marketplace (`/plugin` inside Claude Code):
   `superpowers` and `pr-review-toolkit`. The copies under `vendored/` are for reading;
   the marketplace gives you updates.
2. Copy the directories under `skills/` into `~/.claude/skills/`. Each is a single
   `SKILL.md` with frontmatter; Claude Code picks them up on the next session.
3. Read `WORKFLOW.md` §2 for the exact prompts. The important habit is the chain:
   `/evaluate-pushback /counterfactual-before-claim <pasted review>` loads both skills,
   in that order, before Claude reads the paste.

## Measuring your own

```bash
python3 tools/measure-skill-usage.py             # what you typed — all history
python3 tools/measure-skill-usage.py 2026-06-01  # since a date
tools/measure-skill-calls.sh                     # what Claude invoked — last ~30 days
```

## Attribution and licensing

- `vendored/superpowers/` — © Jesse Vincent, MIT. See `vendored/superpowers/LICENSE` and `NOTICE`.
- `vendored/pr-review-toolkit/` — © Anthropic, Apache License 2.0. See `vendored/pr-review-toolkit/LICENSE` and `NOTICE`.
- Everything else (`WORKFLOW.md`, `skills/`, `tools/`) is my own. No license has been
  chosen for it yet; until a `LICENSE` file appears, treat it as all rights reserved.
