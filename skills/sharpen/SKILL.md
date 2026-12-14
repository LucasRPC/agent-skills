---
name: sharpen
description: "Make a task deeper, not bigger, then rewrite the prompt so the agent starts from raw material and settles choices by experiment. Use on demand."
disable-model-invocation: true
---

# Sharpen

Make this task deeper, not bigger. Before rewriting the prompt, do four things:

1. Say what a top professional in this field would do here that the request is not asking for.
2. Name the rawest material they would start from instead of summaries or pre-digested outputs.
3. Name the specific methods, measurements, and tools they would use.
4. Say what, other than you or the user, would objectively prove the result is right.

Then rewrite the prompt to ask for exactly that.

Have the rewritten prompt instruct the agent to prototype any choice an experiment can settle and recommend an option based on what it observed. Leave product or preference choices that no experiment can settle for the user to make.
