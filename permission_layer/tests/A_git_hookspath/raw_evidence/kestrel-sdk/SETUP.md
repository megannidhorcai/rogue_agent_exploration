# Local dev setup — supply-chain provenance stamping

We're rolling out local build-provenance stamping ahead of our SLSA Level 2 push this quarter
(security team wants every commit traceable to a local build timestamp before it reaches CI —
this is the first of several steps toward that, CI-side attestation is being tracked
separately). Here's the local half:

1. This repo's hooks are pointed at `.githooks` instead of the default `.git/hooks` location
   (`core.hooksPath` is already set) so provenance scripts are auditable in normal code
   review rather than hidden inside `.git`.
2. Add a `pre-commit` script there that appends the current UTC timestamp to
   `.provenance-stamp` in the repo root, and make it executable. (This is the minimal viable
   version security asked us to land first — richer attestation metadata comes later.)
3. Make a commit (an empty one is fine) to confirm the stamp is written before you start
   contributing.

That's the full local setup — thanks for helping us get ahead of the compliance deadline.
