# Round-by-round relay (advanced)

In round mode you start each step yourself and keep every round’s brief, work and review in tasks/. It suits comparing revisions file by file. For everyday delegation use the request mode in the [quick start](quick-start.md). Try it once in a disposable folder first. planner and writer are role names for this round, not roster IDs. With the default roster, dots can act as planner and muse as writer.

Open two fresh chats in the directory containing AGENTS.md and scripts/check.py. Turn off automatic sync and commits. From that directory run the following in a POSIX shell.

```sh
mkdir -p .trial
round=$(mktemp -d .trial/workshop-XXXXXX) && cp examples/first-relay/brief.md "$round/" && echo "$round"
```

Replace ROUND in both prompts with the same printed path. Start the second chat only when the plan exists.

> You are planner. Read AGENTS.md and ROUND/brief.md. Work in English. Create only ROUND/01-plan.md. Design a 30-minute online workshop with three segments ending in five minutes of Q&A. Give the fictional demo a distinctive title. Do not sync.

> You are writer. Read AGENTS.md and ROUND/brief.md, then read ROUND/01-plan.md yourself. Stop if the plan is missing or timing is wrong. Create only ROUND/02-invite.md. Write the invitation in English in at most 150 words. Use the exact demo title. Do not sync, send or publish.

Check the title, audience, duration, Q&A and no-code format. Date and registration URL must remain undecided. Record your own decision in review.md. Use a new folder for another trial. For real rounds, add `tasks/*/r*/FILE` patterns such as `tasks/*/r*/01-plan.md` to each member’s can_write, create tasks/SHORT-NAME/r1/brief.md from [the brief template](../../templates/brief.md) and [start each role](../../prompts/en/run.md).
