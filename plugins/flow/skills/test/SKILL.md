---
name: test
description: Write or improve tests for a change so that it is actually proven to work - choosing the right level, covering edge cases and failure paths, and confirming the tests can fail. Use when adding tests, fixing a bug, raising coverage on a diff, or when asked whether code is properly tested.
---

# Testing a change

The point of a test is to fail when the behaviour breaks. A test that cannot fail is worse than none, because it reports safety that does not exist.

## Before writing

1. Find how this repo tests: framework, file layout, naming, fixtures, how to run one test and how to run all. Copy the existing style; do not introduce a second framework.
2. List the behaviours the change adds or alters, in plain words. Each one is a test case. Test behaviour through the public interface, not private internals.

## What to cover

For each behaviour, consider:

- The normal case.
- Boundaries: empty, one, many; zero, negative, maximum; first and last.
- Invalid input: wrong type, missing field, malformed, oversized.
- Failure of dependencies: timeout, error response, partial result.
- State: repeated calls, ordering, concurrent access where relevant.
- Security-relevant paths: unauthenticated, unauthorized, hostile input.

Not every item applies to every change. Pick the ones where a real bug is plausible.

## Choosing the level

- Pure logic → unit test.
- Code whose job is talking to something (database, HTTP, filesystem) → integration test against the real thing or a faithful local stand-in. Mocking the thing under test proves nothing.
- A user-visible flow → one end-to-end test for the main path; leave the edge cases to lower levels.

Mock only at boundaries you do not own (third-party APIs, the clock, randomness).

## Bug fixes

Write the test first, run it, and watch it fail for the right reason. Then fix. A regression test that never failed has not been shown to cover the bug.

## Quality bar

- One reason to fail per test. The name states the behaviour: `rejects_expired_token`, not `test_token_2`.
- Assert on specific values, not just "no exception" or "is truthy".
- No dependence on test order, wall-clock time, network, or leftover state.
- No logic in tests (loops and conditionals hide which case failed); use table-driven or parameterized tests.
- Never weaken or delete an existing assertion to make the suite pass. If an old test is wrong, say so and explain why.

## Prove the tests work

1. Run the new tests; they pass.
2. Break the code under test on purpose (flip a condition, return early) and confirm a new test fails. Restore the code.
3. Run the full suite to confirm nothing else broke.

Report the commands run and their actual results, including any test left failing or skipped and why.
