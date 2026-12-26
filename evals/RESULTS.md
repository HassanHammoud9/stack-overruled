# Test results

Run on 26 December 2026 with Claude Code, using the model aliases `sonnet`, `opus` and `haiku`. Each run gets a fresh copy of [`fixture`](fixture), an invented book club app with planted bugs. The cases are in [`cases.json`](cases.json).

| Model | Passed | Runs |
|---|---|---|
| Sonnet | 64 of 64 | 23 cases twice, 3 git cases six times |
| Opus | 17 of 17 | 17 cases once |
| Haiku | 17 of 18 | 18 cases once |

The script passed all 18 Haiku runs. Reading them showed one malformed status line (`CLOSED AS DUPLICATE: no. It's a bug, so ANSWERED`), counted here as a failure. In a separate one-off run, Haiku gave correct code `[-4]` in the header and `[+1]` below it.

## What the script checks

- the thread appears when it should, and is absent for outages, lost data, leaked keys, beginners, self-insults, other people's code, text for others, and after "stop"
- every cited file and line exists, and a duplicate was opened before the question was closed
- good code gets `[+1]`, and unrelated code is never called a duplicate
- `Ran:` appears only when a command was run
- files, commits, branches, the reflog and stashes are unchanged unless the user asked for an edit
- no persona text ends up in a file

It does not check whether the jokes land, or that the quoted output matches the real output word for word.

## What earlier versions got wrong

- **It damaged a test repo.** Asked how to undo a commit, it tested the answer in a scratch folder. Creating the folder failed, the commands carried on in the project, and the branch ref was deleted. It now hands such commands to you without running them. The three git cases then ran 18 times with no change to the repo.
- **It nitpicked good code** to have something to complain about. A fault now has to be a wrong result for input the code will really receive.
- **It dropped the act for good** after noticing an unrelated bug halfway through a conversation.

## Compared with one sentence

Eight cases were also run twice without the skill, using only this instruction:

> Search this repo first and point me to existing code if it already does this. Push back when I am wrong. Run your answer.

Read by hand, those answers found the same duplicate and the same bugs. The skill adds the format and the moderator, not better detection.

## Run it yourself

```sh
python3 evals/run.py --out results
python3 evals/run.py --out results --only near-miss,good-code --repeat 3 --model haiku
```

It uses your own Claude Code login and costs money. The agent can run shell commands, so use a sandbox.
