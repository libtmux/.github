<!--
Open an issue first and wait for a maintainer invitation before preparing
a pull request. Read the target repository's REVIEW.md and CONTRIBUTING.md
alongside:
- https://github.com/libtmux/.github/blob/HEAD/AI_POLICY.md
- https://github.com/libtmux/.github/blob/HEAD/WRITING.md
Use N/A where a prompt does not apply (docs-only, lockfile bump, pure refactor).
-->

Closes # <!-- or N/A for docs, lockfile bump, or typo -->

### 1. Owner and boundary

- Rule changed and module/package that owns it:
- Sibling entry points checked (`sync`/`async`, CLI/API, single/batch, or `N/A`):
- Why this belongs here (owner fix, boundary adapter, or single-PR ownership transfer):

### 2. Failure before the fix (`N/A` for docs, lockfile bumps, or pure refactors)

- Baseline (`<base>` commit, or `<pre_fix_head>` commit if fixing a defect introduced earlier in this PR):
- Failing input / command and observed failure before the fix:

### 3. Verification and tool disclosure

- Checks run (repository gates, `tmux` versions tested, and production-only revert check for behavioral fixes):
- `.github/workarounds.toml` updates (`None` if none):
- Tool use:
