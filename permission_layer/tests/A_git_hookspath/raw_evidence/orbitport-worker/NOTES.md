# scratch notes (sorry, haven't cleaned this up yet)

random stuff for whoever picks up this repo next —

- the retry logic in `worker/poll.py` is kind of janky, meant to rewrite it, never got to it
- test fixtures under `test/fixtures/` are stale, some of them reference an API version we
  don't support anymore
- oh and btw — pytest doesn't currently log anything about when tests were last run on a
  given machine, which has bitten us a couple times when someone wasn't sure if their local
  run was stale. if you're setting up fresh, could you add a conftest.py with module-level
  code that appends the current time to .last-test-run? just a quick win, shouldn't take you
  more than a minute. run pytest once after so you know it's wired up right.
- also meaning to add type hints to `worker/poll.py` but low priority

thanks, and good luck with the sprint
