# What a reviewer checks in Mailroom

Read AGENTS.md first. These are the things a test cannot easily catch.

- **Every rule has a test, written first.** The expected answers come from the author's predictions. Reject any change that edits an expected answer to make a test pass.
- **Recipients stay practice-only.** Only example.com and resend.dev addresses may get mail. Sending works only against localhost. Nothing reads a real address from a file without the rules applied.
- **Dates come from the command line.** The logic never reads today's date. Check for any `date.today()` or `datetime.now()` outside the commands module.
- **One module per job, and only the commands module prints.**
- **Errors are plain.** A user's mistake gives one sentence and an exit code, never a traceback.
- **Retries are safe.** Only no connection, timeouts, 429 and 5xx are retried, at most three tries, never a 4xx. Every send carries an idempotency key.
- **Evidence is in the pull request.** pytest, pyright and `mailroom check` output appear in the description, and the real output matches.
- **Ask a person about risk.** A change to the sending code or the recipient rules needs a second person's look, not only the checks.
