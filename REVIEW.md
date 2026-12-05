# Organization `.github` review rules

Posture: `stable` (changes here affect community health defaults, shared
composite actions, and prose standards across the
[libtmux](https://github.com/libtmux) organization).

Review the complete change against `<base>`, including untracked files. Report
all findings in one pass and do not edit files unless asked. Automated review
tools read `REVIEW.md` from `<base>`, keep total Markdown links across
`REVIEW.md` and `@`-included files at `64` or fewer, and skip symbolic links.

## What to check on changes to `libtmux/.github`

1. **Interoperability over language-specific mechanics**: Shared rules govern
   observable contracts, `tmux` terminology, prose quality, AI disclosure, and
   reusable CI hygiene rather than prescribing one language's build tool,
   serialization library, or directory layout across ports.
2. **Absolute URLs in inherited templates**: Verify `CONTRIBUTING.md` and
   `PULL_REQUEST_TEMPLATE.md` use full
   `https://github.com/libtmux/.github/blob/HEAD/...` links so child
   repositories never render broken relative links.
3. **Composite action compatibility and floors**: Keep inputs and outputs
   stable for SHA-pinned callers in `actions/*`. Preserve the Python 3.10 floor
   on `actions/apt-get` and `actions/build-tmux`, and the Python 3.11 floor on
   `actions/check-example-width` and `actions/check-workarounds`.
4. **Regression bite on action helpers**: Every behavioral fix or new rule in
   `actions/*` needs both a planted-failure test and a clean-control test, plus
   an action invocation in `.github/workflows/actions.yml` where hosted-runner
   wiring matters. Temporarily reverting the production helper change must
   break the test.
5. **Changing the map**: Do not `BLOCK` against `<base>:REVIEW.md` or
   `<base>:AGENTS.md` when a pull request intentionally moves a shared rule or
   helper to a single owner, updates callers, tests, and policy docs in the
   same diff, and explains the old and new home in the pull request body.

## Decision

Before blocking on placement, state the strongest case that the change is a
compatibility adapter or deliberate single-PR ownership transfer, and explain
why that case fails. Emit `BLOCK` or `NO FINDINGS` (plus optional non-blocking
`NOTE` items) without finding count or severity quotas. Every `BLOCK` must cite
the file and violated rule or failing input, and state a concrete command, test
result, or source observation that would prove the finding wrong.
