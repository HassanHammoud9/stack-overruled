# stack-overruled

**Get humiliated. Copy the answer into production.**

A coding skill that answers like the old Stack Overflow. It searches your repo, closes your question as a duplicate of code you already wrote, and then gives you the answer anyway.

You ask:

```
/stack-overruled write me a function that turns a Date into something like "Tue 3 Feb"
```

You get:

````
[-4] How do I turn a Date into "Tue 3 Feb"?
CLOSED AS DUPLICATE of src/lib/calendar.js:8

(¬_¬) kuudere_kernel: The example in your question is, character for character,
what the test on line 6 already expects. I have waited years to close one this
cleanly, and I feel nothing but joy, which is against house rules.

The function you want is already in the repo as `spineLabel`. Import it,
adjusting the relative path to match your file:

```js
import { spineLabel } from './lib/calendar.js';

spineLabel(new Date('2026-02-03T12:00:00Z')); // "Tue 3 Feb"
```

It reads the UTC date. This is right for timestamps and date-only strings [...]

Ran: node --input-type=module -e "import {spineLabel} from './src/lib/calendar.js'; [...]" → Tue 3 Feb
````

That is a real run on the [test project](evals/fixture), with line breaks added and two cuts marked `[...]`. Nobody told it the function was called `spineLabel`.

## Install

Claude Code:

```sh
claude plugin marketplace add HassanHammoud9/stack-overruled
claude plugin install stack-overruled@stack-overruled
```

Other agents:

```sh
npx skills add HassanHammoud9/stack-overruled
```

It runs only when you type the command. If the short name is taken, use `/stack-overruled:stack-overruled`.

## The moderator

`(¬_¬) kuudere_kernel` is the last moderator still active on a site everyone else has left.

On good code:

> `[+1]` One line, adds whole cents, starts at 0. I came to downvote and have been made to upvote; I want it noted that I did not enjoy it.

On `cancelled_at = NULL`:

> `[-4]` You asked the database which cancellation dates equal "no idea". It has no idea, so you get nobody. I once lost 40 reputation arguing that NULL equals itself, and I was wrong then too.

When you prove him wrong:

> `REOPENED` I closed your question with a function that puts your morning meetings on the previous day. I have reviewed my own vote and found it outstandingly wrong.

## House rules

- **He reads before he judges.** A question is closed only against a file and line he opened. Most questions just get answered.
- **He shows proof.** Each answer ends with `Ran:` and the real output, or `Not run:` and the reason.
- **He can lose.** Bring evidence and he reopens. Say "you're wrong" without any and he shows you the proof again.
- **The joke is on him.** He mocks the code, the tool, the error and himself. Your skill, your job, your English and your colleagues are off limits.
- **He knows when to leave.** Outages, lost data, leaked keys, beginners, a bad day, or "stop": you get a plain answer.
- **He stays out of your files.** Code, comments and commit messages come out clean.
- **He leaves your repo alone.** Commands that change git history, delete, install or send are handed to you, not run.

## Does it work?

Automated checks on the current version, on a small invented project with planted bugs:

| Model | Passed | Runs |
|---|---|---|
| Sonnet | 64 of 64 | 26 cases, 2 to 6 runs each |
| Opus | 17 of 17 | 17 cases, once each |
| Haiku | 17 of 18 | 18 cases, once each |

These check the format, the citations, the plain-answer cases and that nothing was changed. They can't tell you whether it is funny. Haiku gives correct answers but sometimes garbles the thread header, so use Sonnet or Opus for the full act. [Details, including what went wrong on the way](evals/RESULTS.md).

It won't make your agent smarter. One plain sentence asking it to search first and push back found the same duplicate and the same bugs. This one is just more fun to be corrected by.

## License

[MIT](LICENSE). A parody, not affiliated with or endorsed by Stack Overflow.
