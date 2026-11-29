I think AGENTS.md is what keeps Claude on the rules between sessions, so I'll write it before any code. I expect the repo to be a single Python package with pyproject.toml and no code yet.

## Step 1

I expect 24 subscribers in total, with 8 in each of the three groups: tea-curious, gift-buyers and daily-drinkers. I'll write the tests with these numbers before the code.

## Step 2

With the run date 20 November 2026, the last 30 days reach back to 21 October, and that day counts. So I expect 7 new subscribers. The next send after 20 November is Monday 7 December 2026, and the one after that is Monday 4 January 2027.

## Step 3

I think Mailroom will crash, because 2026-02-30 is not a real day. I expect the last line to say ValueError: day is out of range for month, and the lowest line in my own code to be in joined_in_window in join_window.py, where the date is read.

## Step 4

I expect 3 subscriber tests after the move, one per behavior: 24 in total, 8 in each group, and a six-row copy that prints 6. I expect no checks.py to be left to delete, because the counts are already tests.

## Step 5

My six subject cases:
- "The Steep Club opens Monday" is fine.
- A subject of exactly 50 characters is fine.
- A subject of 51 characters is too long, one problem.
- An empty subject is one problem: it is empty.
- A subject of only spaces is one problem: it is empty.
- An issue with no Subject line is one problem: the subject is missing.

I expect the subject checks to fail first, and to pass after the code. I will not change these answers.

## Step 6

My cases: issues/issue-01.md has no problems. A preview of 91 characters is one problem. No {{first_name}} in the body is one problem. Two links is one problem, and a link starting http:// still counts as a link. No footer and no greeting is two problems. I expect each broken copy to get exactly its own problem, and the one with no footer and no greeting to get two.

## Step 7

A reader sees 20 characters in "👍🏽 Thanks for joining": one emoji, a space, and 18 letters and spaces. I think Python len() will say 21, because the thumbs-up and its skin tone are two separate code points. I will count with len(), so the emoji counts as 2.

## Step 8

I expect the tests that import main from mailroom.subscribers to break when the code moves, and only those, because they name the old module. Their expected answers do not change. The output of every command should be the same before and after.

## Step 9

I think pyright will flag the text "2026-11-20" as the wrong type for the run date, before anything runs. I expect pytest to fail at runtime with a TypeError, because you cannot subtract a timedelta from a string. The fix is to pass a real date, not to change the type hint.

## Step 10

I expect print(subscriber) to show Subscriber(first_name='Ayesha', last_name='Khan', email='ayesha.khan@example.com', group='tea-curious', joined_on=datetime.date(2026, 9, 14), consent='waitlist form'), because a dataclass prints its fields by name. personalize("Ayesha") should put Ayesha where {{first_name}} was, and leave {{unsubscribe_url}} alone.

## Step 11

I expect the model to accept Maria, Sara, Tom and Ines, and reject Omar, Lena, Kofi and Hana. Omar has no email, Lena has no consent, Kofi writes "Gift Buyers" with capitals, and Hana writes her date as 21/10/2026. Sara and Tom look fine by shape, so the model should let them through. Later rules will catch them.

## Step 12

Sara is accepted by the model, because gmail.com is a valid address shape. Our own rule should reject it, because only example.com and resend.dev are for practice. Tom is accepted by the model too, because 2027-01-15 is a real date. The run date cannot live inside the model, because the model does not know the run date; it only checks shape. So I will keep the run date as our rule.

## Step 13

Stop everything: no file, and wrong columns. Those mean the file is not the file we expect, so nothing can be read. Report and carry on: a bad date in one row, and a Gmail address. Each row is its own problem, and the rest of the file still gets checked. An issue with two links is also report and carry on, because the check lists every problem it finds. I expect new-signups.csv to give 2 accepted and 6 rejected, with exit code 1, and a missing file to give exit code 2 with one plain sentence.

## Step 14

JSON has no date type, so the run date will go in the file as a text value: "2026-12-07". The company address and the unsubscribe link are fixed values for this newsletter, so I will put them in one place in the code and fill them in from there. I expect 24 entries, and no leftover placeholders.

## Step 15

I expect the practice server to answer 200 OK for a good email, with a body that holds an id and the email text. Tests will not need the server: they use a fake transport that records each request.

## Step 16

I expect 422 for a request with no subject, with the server message "Missing required field: subject". I expect 404 for an unknown id. And with the server switched off, I expect a connection refused error, which Mailroom should turn into a plain sentence that says how to start the server. A 4xx is never retried.

## Step 17

Sending one by one with a 0.3 second wait before each request should take about 7.2 seconds for 24 emails, since 24 times 0.3 is 7.2. With five at a time, the waits overlap in five groups, so about 1.5 seconds: 24 divided by 5 is about 5 rounds, each with a 0.3 second wait. The answers should come back in the plan order, and never more than five should be in flight at once.

## Step 18

I expect the SDK never to retry on its own. Its source sets a timeout of 30 seconds and makes one request per call. I will retry only when there is no connection, a timeout, a 429 or a 5xx, at most three tries, never a 4xx. Each send gets an idempotency key made from the issue and the recipient, so a retry cannot send twice.

## Step 19

The report command touches: a new report module (the counting), the commands module (the report command and writing sent.json), the sending module (recording each id, recipient and status), and new tests. It does not touch the subject, preview or sign-up rules, and it does not touch the data files.

## Step 20

The tests would catch a preview that repeats the subject, because the rule is a plain comparison. The type checker would catch nothing new, since both are just text. Only a person can say whether a preview adds something new to the subject, so that judgement stays with the reviewer.

## Step 21

GitHub will run the checks on every pull request. If I open a pull request that only makes the subject 56 characters, the subject check should fail, and once main protects the check, GitHub should refuse the merge. I expect that because the check runs the same rules I run here.

## Step 24 (regression)

The checks let an http:// link through, because they only count links. I expect a test with a single http:// link to fail first, and then the rule to make it one problem. I also expect the old two-link test to change: an issue with two links, one of them http://, should now have two problems, as the workbook says.

## Step 25

The guard reads a hook tool call as JSON from standard input. For send-email and send-batch-emails it checks every to, cc and bcc address. Any address that is not at example.com or resend.dev gets exit code 2 and a reason on standard error. Anything else, including a tool it does not know, gets exit code 0. Exit 2 is the code Claude Code reads as "block this, and show the message", so the guard must use it for a refusal.
