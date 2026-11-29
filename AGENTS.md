# AGENTS.md

- Naqshar-Mailroom is a command-line tool for one newsletter, for clients and leads of Naqshar Architect Studio. It reads the subscribers, checks an issue, and sends it to a practice mail server.
- Use uv for everything.
- Never use a real person's email address. Use @example.com, and @resend.dev for practice sends.
- Write behaviors first: the expected answers are given, they are written as tests, shown failing, then the code is written.
- Commit and push after every step.
- When something breaks, show the full error before changing anything.
- Dates come from the run date argument, never today(). Never read today's date inside the logic; only the command line may.

- Subject and preview length count what Python's len() counts (code points), so an emoji with a skin tone counts as 2.
- One module per job. Only the commands module prints.
- Every function has type hints, and pyright must be clean.
- Pass Subscriber and Issue objects around, never raw rows or raw text.
- Data from outside goes through the model before any code uses it.
- The model checks the shape. Our own rules check the meaning.
- Report every problem with its row. No traceback for a user's mistake.
- Retry only what can succeed later, and every send has an idempotency key.
- Mailroom keeps the httpx sender; the resend package is shown alongside it in sdk_send.py for comparison.
- A pull request shows its evidence.
- Links must be https. An http:// link is a problem of its own.
- Undo a bad merge with a revert pull request, then add the test that would have caught it.

## How I learn

I have completed up to 13.12. I update this number as I learn.

Write only with what I have learned. If something new would help, stop and name it in one line; I decide.
