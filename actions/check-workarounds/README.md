# check-workarounds

Fail a job when a temporary upstream workaround declared in
`.github/workarounds.toml` has met its lockfile removal condition, points at a
missing or documentation file, omits its source citation, or uses a calendar
date instead of a version predicate.

## Usage

```yaml
- uses: actions/checkout@<full-commit-sha>
  with:
    persist-credentials: false

- uses: libtmux/.github/actions/check-workarounds@<full-commit-sha>
```

Pin the action to a full commit SHA. The job needs Python 3.11 or later, which
every hosted `ubuntu-24.04` runner ships. Repositories without
`.github/workarounds.toml` pass with zero entries checked.

## Inputs

| Input | Default | Meaning |
| --- | --- | --- |
| `root` | `.` | Repository root to check, relative to the job working directory or absolute. |
| `manifest` | `""` | Optional manifest path; defaults to `<root>/.github/workarounds.toml`. |

The action prints a JSON summary (`{"ok": ..., "checked": ..., "problems": ...}`)
and, on a GitHub runner, emits `::error` annotations for each violation.

## What it checks

Each `[[workaround]]` table in `.github/workarounds.toml` declares an upstream
defect and the condition that retires the local workaround:

```toml
[[workaround]]
id = "vcspull-daemon-url-schemes"
path = "src/vcspull/validator.py"
owner = "libvcs"
issue = "https://github.com/vcs-python/libvcs/issues/546"
remove_when = "pypi:libvcs>=0.49.0"

[[workaround]]
id = "tmux-control-client-early-disconnect"
path = "src/libtmux/_internal/control_mode.py"
owner = "tmux"
issue = "https://github.com/tmux/tmux/issues/5004"
issue_only = true
reason_no_lock = "System C binary checked via tmux -V; drop at floor 3.7."
```

- **Source file and citation**: `path` must resolve inside the repository to a
  non-documentation source file (unless `allow_doc_path = true`) whose contents
  mention either `id` or `issue`.
- **Lockfile predicates**: `remove_when` takes `<pypi|cargo|npm>:<pkg>>=<ver>`
  and compares against minimum locked versions in `uv.lock`, `Cargo.lock`,
  `pnpm-lock.yaml`, `package-lock.json`, or exact pins in `package.json`.
  Pre-releases sort below final releases (`dev < alpha < beta < rc < final <
  post`). Once the locked version meets or exceeds `<ver>`, the check fails so
  the workaround is deleted in the same dependency bump.
- **No calendar dates or silent lockfile skips**: Calendar dates (`YYYY-MM-DD`)
  are rejected. `issue_only = true` requires `reason_no_lock` and is rejected
  whenever `owner` appears in a repository lockfile.

## Development

The helper is `check_workarounds.py`: typed Python for 3.11 and later, standard
library only. Run its unit tests and doctests from the repository root:

```console
$ uv run \
    --group dev \
    pytest actions/check-workarounds
```
