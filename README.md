# claude-code-workflow

My Claude Code workflow, expressed entirely as skills: which skill runs, in which
session, in what order — and the full text of every skill involved.

It is a two-session, two-role loop. One session **builds** and holds all the context;
a second session with an **empty** context **reviews**. Review text moves between them
by pasting, and every paste is prefixed with the skills that tell Claude how to treat it.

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

**[WORKFLOW.md](WORKFLOW.md)** walks each loop step by step.

## What is in here

| Path | What |
|---|---|
| `WORKFLOW.md` | The workflow, skill by skill |
| `skills/` | The seven skills I wrote for it — copies of `~/.claude/skills/<name>/SKILL.md` |
| `vendored/superpowers/` | The skills this workflow uses from the [superpowers](https://github.com/obra/superpowers) plugin (v6.3.0, MIT), unmodified |
| `vendored/pr-review-toolkit/` | Anthropic's pr-review-toolkit plugin — the `review-pr` command and its six agents (Apache-2.0), unmodified |

## Setup

1. Install the two plugins from the official marketplace (`/plugin` inside Claude Code):
   `superpowers` and `pr-review-toolkit`. The copies under `vendored/` are for reading;
   the marketplace gives you updates.
2. Copy the directories under `skills/` into `~/.claude/skills/`. Each is a single
   `SKILL.md` with frontmatter; Claude Code picks them up on the next session.
3. Follow `WORKFLOW.md`. The habit that matters most is the chain:
   `/evaluate-pushback /counterfactual-before-claim <pasted review>` loads both skills,
   in that order, before Claude reads the paste.

## Attribution and licensing

- `vendored/superpowers/` — © Jesse Vincent, MIT. See `vendored/superpowers/LICENSE` and `NOTICE`.
- `vendored/pr-review-toolkit/` — © Anthropic, Apache License 2.0. See `vendored/pr-review-toolkit/LICENSE` and `NOTICE`.
- `WORKFLOW.md` and `skills/` are my own. No license has been chosen for them yet; until a
  `LICENSE` file appears, treat them as all rights reserved.
