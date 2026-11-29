# Mailroom

Mailroom is a command-line tool for one newsletter. It counts subscribers, checks an issue before it goes out, imports sign-ups, and sends a plan to the practice mail server.

## Using the guard in the Email Studio

Claude Code can call `mailroom guard` before any email tool runs. It reads the hook's tool call as JSON on standard input.

```bash
echo '{"tool_name":"send-email","tool_input":{"to":["delivered@resend.dev"]}}' | uv run mailroom guard
echo $?   # 0: allowed
echo '{"tool_name":"send-email","tool_input":{"to":["sara@gmail.com"]}}' | uv run mailroom guard
echo $?   # 2: refused, with the reason on standard error
```

Practice mail goes only to example.com and resend.dev addresses. Any other recipient exits with code 2.

## Checking an issue

```bash
uv run mailroom check issues/issue-01.md   # prints OK, or each problem, exit 1
```
