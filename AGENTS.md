# AGENTS.md

Rules for this repository: the community health files of the
[libtmux](https://github.com/libtmux) organization. GitHub applies a file here
to every repository in the organization that has none of its own, so one change
here changes all of those repositories.

Follow the conventions already in the tree, and keep a change scoped to what
was asked for.

## What is here

Organization defaults that GitHub reads, and the policies they link to:

| Path | What it is |
| --- | --- |
| [profile/README.md](profile/README.md) | The public profile rendered on [github.com/libtmux](https://github.com/libtmux) |
| [assets/](assets/) | Canonical `logo.svg` and `logo.png` used by `profile/README.md` |
| [SECURITY.md](SECURITY.md) | The security policy and private vulnerability reporting route of every repository without its own |
| [CONTRIBUTING.md](CONTRIBUTING.md) | The contributor workflow and verification expectations of every repository without its own |
| [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md) | The pull request template of every repository without its own |
| [AI_POLICY.md](AI_POLICY.md) | How the libtmux and tmux-python projects treat AI tools, which the template links |
| [WRITING.md](WRITING.md) | Shared writing, CommonMark, README shape, comment, and commit conventions |
| [REVIEW.md](REVIEW.md) | Review rules for changes to this `.github` repository and its shared actions |
| [README.md](README.md) | What the repository is for |
| [actions/](actions/) | Composite actions the ports share, each with its README, tests and typed Python helper |
| [.github/workflows/actions.yml](.github/workflows/actions.yml) | Runs the checks and an integration build for those actions |

## Changing an action

A port pins an action by commit SHA, so a merged change reaches no port until
that port moves its pin. Keep an action's inputs and outputs stable, and say
in the commit when a change breaks a caller.

From the repository root, run the same checks as CI:

```console
$ uv run --group dev ruff format --check
```

```console
$ uv run --group dev ruff check
```

Check the apt and tmux build helpers on their Python 3.10 floor:

```console
$ uv run --group dev ty check --error-on-warning --python-version 3.10 actions/apt-get actions/build-tmux
```

Check all actions and tests on Python 3.11, the minimum supported by the example-width and workarounds helpers:

```console
$ uv run --group dev ty check --error-on-warning
```

```console
$ uv run --group dev pytest
```

## Which policy applies

- Code and design review for changes in this repository:
  [REVIEW.md](REVIEW.md)
- Contributor expectations across repositories without a local guide:
  [CONTRIBUTING.md](CONTRIBUTING.md)
- Documentation, user-facing text, comments, and commit messages:
  [WRITING.md](WRITING.md)
- Use of AI tools, issues, and pull requests from contributors:
  [AI_POLICY.md](AI_POLICY.md)
- Vulnerability reporting, security scope, and supported versions:
  [SECURITY.md](SECURITY.md)

Each file is the single home for its subject.

## Change discipline

- Make the smallest coherent change that solves the verified problem.
- Check which repositories a change reaches before making it: a repository
  with its own copy of a file ignores the default here.
- Keep a rule that only one repository needs in that repository.
- Use absolute links in any file GitHub shows in another repository, such as a
  template. A relative link there resolves against that repository.
- Check that every link answers and every anchor exists before committing.

## Python typing

Give callers the most precise signature that covers supported behavior. Use
`object` for a parameter only when every value is valid or when the function
accepts unknown input for validation. Narrow unknown values before using them.
Reserve `Any` for an inherently dynamic interface where Python cannot express
the input contract. Explain the reason there and keep unchecked values out of
the rest of the API.

Before weakening a type, inspect real callers and try a precise alternative.
A union can describe known alternatives, a protocol can name the operations a
caller must provide, and a type parameter can preserve the relationship between
an input and its result. Try both a supported call and a plausible misuse with
ty. Check what downstream callers infer, whether the error is understandable,
and whether existing valid calls still work. Never widen a type, cast a value,
or suppress a diagnostic solely to make the checker pass.

## References

- [Creating a default community health file](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)
- [libtmux.org](https://libtmux.org/), the documentation of every port
- [libtmux](https://libtmux.git-pull.com/), the Python library the ports
  build on
