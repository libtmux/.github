"""Verify declared workaround removal conditions against repository lockfiles.

Each ``[[workaround]]`` entry in ``.github/workarounds.toml`` declares:

- ``id``: stable kebab-case identifier cited in the target source file
- ``path``: repository-relative code path containing the workaround
- ``owner``: upstream package or external tool that owns the root cause
- ``issue``: pinned upstream issue, pull request, commit, or specification URL
- ``remove_when`` (optional only when ``issue_only = true`` for a non-lockfile
  tool): ``"<ecosystem>:<package>>=<version>"`` where ``<ecosystem>`` is
  ``pypi``, ``cargo``, or ``npm``. The check fails once every locked copy of
  ``<package>`` meets or exceeds ``<version>``.

Examples
--------
>>> sample_toml = '''
... [[workaround]]
... id = "vcspull-daemon-url-schemes"
... path = "src/vcspull/validator.py"
... owner = "libvcs"
... issue = "https://github.com/vcs-python/libvcs/issues/546"
... remove_when = "pypi:libvcs>=0.49.0"
... '''
>>> locks = {"pypi": {"libvcs": "0.48.0"}, "cargo": {}, "npm": {}}
>>> check_entries(
...     parse_workarounds(sample_toml),
...     locks,
...     existing_paths={"src/vcspull/validator.py"},
... )
[]
>>> version_key("0.49.0-rc.1") < version_key("0.49.0") < version_key("0.49.1a1")
True
>>> version_key("0.49") == version_key("0.49.0")
True
>>> locks_bumped = {"pypi": {"libvcs": "0.49.0"}, "cargo": {}, "npm": {}}
>>> [
...     e["reason"]
...     for e in check_entries(
...         parse_workarounds(sample_toml),
...         locks_bumped,
...         existing_paths={"src/vcspull/validator.py"},
...     )
... ]
['condition met (pypi:libvcs is 0.49.0 >= 0.49.0); remove workaround']

"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys

if sys.version_info < (3, 11):
    sys.exit("check_workarounds.py needs Python 3.11 or newer")

import tomllib

COND_RE = re.compile(r"^(pypi|cargo|npm):([A-Za-z0-9_./@-]+)>=([0-9][0-9A-Za-z._-]*)$")
DATE_ONLY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISSUE_URL_RE = re.compile(r"^https://[^/\s]+/[^/\s]+/\S+$")
PRE_SEG_RE = re.compile(r"^(\d+)([A-Za-z]+)(\d*)$")
TAG_NUM_RE = re.compile(r"^([a-z]+)(\d+)$")
EXACT_VER_RE = re.compile(r"^\d+(?:\.\d+)*(?:[-.][0-9A-Za-z.-]+)?$")
PNPM_PKG_RE = re.compile(
    r"""(?m)^\s{2,4}['"]?/?(@?[^'"@\s:]+)@(\d[^'"(\s:]*)(?:\([^)]*\))*['"]?:"""
)
DOC_SUFFIXES = frozenset({".md", ".rst", ".txt", ".adoc"})
ECOSYSTEMS = ("pypi", "cargo", "npm")
DEFAULT_MANIFEST = pathlib.PurePosixPath(".github/workarounds.toml")

STAGE_POST = 1
STAGE_FINAL = 0
STAGE_RC = -1
STAGE_BETA = -2
STAGE_ALPHA = -3
STAGE_DEV = -4

TailSegment = tuple[int, int, str]
VersionKey = tuple[tuple[int, ...], int, tuple[TailSegment, ...]]


def normalize_pkg(eco: str, name: str) -> str:
    """Normalize package names per ecosystem rules (PEP 503 for PyPI)."""
    if eco == "pypi":
        return re.sub(r"[-_.]+", "-", name).lower()
    if eco == "cargo":
        return name.lower()
    return name


def _tag_stage(tag: str) -> int:
    if tag.startswith("post"):
        return STAGE_POST
    if tag.startswith("dev"):
        return STAGE_DEV
    if tag in {"a", "alpha"}:
        return STAGE_ALPHA
    if tag in {"b", "beta"}:
        return STAGE_BETA
    return STAGE_RC


def _consume_leading_token(
    tok: str,
    nums: list[int],
    tail: list[TailSegment],
) -> tuple[bool, int]:
    """Consume one release segment before entering pre-release tail mode."""
    if tok.isdigit():
        nums.append(int(tok))
        return (False, STAGE_FINAL)
    inline = PRE_SEG_RE.match(tok)
    if inline:
        nums.append(int(inline.group(1)))
        tag = inline.group(2).lower()
        tail.append((0, 0, tag))
        if inline.group(3):
            tail.append((1, int(inline.group(3)), ""))
        return (True, _tag_stage(tag))
    low = tok.lower()
    tagged = TAG_NUM_RE.match(low)
    if tagged:
        tag_name = tagged.group(1)
        tail.append((0, 0, tag_name))
        tail.append((1, int(tagged.group(2)), ""))
        return (True, _tag_stage(tag_name))
    tail.append((0, 0, low))
    return (True, _tag_stage(low))


def version_key(ver: str) -> VersionKey:
    """Order dev < alpha < beta < rc < final < post releases."""
    base = ver.split("+", 1)[0]
    nums: list[int] = []
    tail: list[TailSegment] = []
    stage = STAGE_FINAL
    in_tail = False
    for tok in re.split(r"[.-]", base):
        if not tok:
            continue
        if not in_tail:
            in_tail, stage = _consume_leading_token(tok, nums, tail)
            continue
        tail.append((1, int(tok), "") if tok.isdigit() else (0, 0, tok.lower()))
    while len(nums) > 1 and nums[-1] == 0:
        nums.pop()
    return (tuple(nums), stage, tuple(tail))


def _record_min(bucket: dict[str, str], name: str, ver: str) -> None:
    prev = bucket.get(name)
    if prev is None or version_key(ver) < version_key(prev):
        bucket[name] = ver


def parse_workarounds(toml_text: str) -> list[dict[str, object]]:
    """Parse ``[[workaround]]`` tables from TOML text."""
    data = tomllib.loads(toml_text)
    raw = data.get("workaround", [])
    if not isinstance(raw, list):
        msg = "'workaround' must be an array of tables"
        raise TypeError(msg)
    return [dict(item) for item in raw if isinstance(item, dict)]


def _load_toml_packages(
    lock_path: pathlib.Path, eco: str, bucket: dict[str, str]
) -> None:
    if not lock_path.is_file():
        return
    data = tomllib.loads(lock_path.read_text(encoding="utf-8"))
    packages = data.get("package", [])
    if not isinstance(packages, list):
        return
    for pkg in packages:
        if isinstance(pkg, dict) and "name" in pkg and "version" in pkg:
            _record_min(
                bucket,
                normalize_pkg(eco, str(pkg["name"])),
                str(pkg["version"]),
            )


def _load_package_lock_json(npm_lock: pathlib.Path, bucket: dict[str, str]) -> None:
    ndata = json.loads(npm_lock.read_text(encoding="utf-8"))
    pkgs = ndata.get("packages", {}) if isinstance(ndata, dict) else {}
    if not isinstance(pkgs, dict):
        return
    for key, info in pkgs.items():
        if (
            isinstance(key, str)
            and key.startswith("node_modules/")
            and isinstance(info, dict)
            and "version" in info
        ):
            pkg_name = key.rsplit("node_modules/", 1)[-1]
            _record_min(bucket, pkg_name, str(info["version"]))


def _load_package_json_exact(pkg_json: pathlib.Path, bucket: dict[str, str]) -> None:
    pdata = json.loads(pkg_json.read_text(encoding="utf-8"))
    if not isinstance(pdata, dict):
        return
    for section in ("dependencies", "devDependencies"):
        deps = pdata.get(section, {})
        if isinstance(deps, dict):
            for name, spec in deps.items():
                spec_s = str(spec).strip()
                if EXACT_VER_RE.match(spec_s):
                    _record_min(bucket, str(name), spec_s)


def _load_npm_packages(repo_root: pathlib.Path, bucket: dict[str, str]) -> None:
    pnpm_lock = repo_root / "pnpm-lock.yaml"
    npm_lock = repo_root / "package-lock.json"
    pkg_json = repo_root / "package.json"
    if pnpm_lock.is_file():
        for match in PNPM_PKG_RE.finditer(pnpm_lock.read_text(encoding="utf-8")):
            _record_min(bucket, match.group(1), match.group(2))
    elif npm_lock.is_file():
        _load_package_lock_json(npm_lock, bucket)
    elif pkg_json.is_file():
        _load_package_json_exact(pkg_json, bucket)


def load_locks(repo_root: pathlib.Path) -> dict[str, dict[str, str]]:
    """Read minimum locked versions from uv, Cargo, pnpm, or npm lockfiles."""
    locks: dict[str, dict[str, str]] = {"pypi": {}, "cargo": {}, "npm": {}}
    _load_toml_packages(repo_root / "uv.lock", "pypi", locks["pypi"])
    _load_toml_packages(repo_root / "Cargo.lock", "cargo", locks["cargo"])
    _load_npm_packages(repo_root, locks["npm"])
    return locks


def _check_path_and_citation(
    entry: dict[str, object],
    existing_paths: set[str] | None,
    file_texts: dict[str, str] | None,
) -> str | None:
    wid = str(entry.get("id") or "<unnamed>")
    rel_path = str(entry.get("path") or "")
    issue = str(entry.get("issue") or "")
    if (
        pathlib.Path(rel_path).suffix.lower() in DOC_SUFFIXES
        and entry.get("allow_doc_path") is not True
    ):
        return f"path '{rel_path}' points to documentation rather than source code"
    if existing_paths is not None and rel_path not in existing_paths:
        return f"path '{rel_path}' does not exist as a regular file inside repository"
    if file_texts is not None and rel_path in file_texts:
        src_txt = file_texts[rel_path]
        if wid not in src_txt and issue not in src_txt:
            return (
                f"path '{rel_path}' contains neither workaround id '{wid}' "
                "nor issue URL"
            )
    return None


def _check_missing_condition(
    entry: dict[str, object],
    owner: str,
    locks: dict[str, dict[str, str]],
) -> str | None:
    in_locks = any(
        normalize_pkg(eco, owner) in locks.get(eco, {}) for eco in ECOSYSTEMS
    )
    if in_locks:
        return (
            f"owner '{owner}' is present in lockfiles; "
            "specify remove_when instead of issue_only"
        )
    if (
        entry.get("issue_only") is True
        and str(entry.get("reason_no_lock") or "").strip()
    ):
        return None
    return "missing remove_when (or issue_only = true with reason_no_lock)"


def _check_condition(
    entry: dict[str, object],
    owner: str,
    cond: str,
    locks: dict[str, dict[str, str]],
) -> str | None:
    if DATE_ONLY_RE.match(cond):
        return (
            "calendar dates are not allowed in remove_when; "
            "use a lockfile predicate or issue_only = true"
        )
    if not cond:
        return _check_missing_condition(entry, owner, locks)
    match = COND_RE.match(cond)
    if not match:
        return (
            f"invalid remove_when '{cond}'; "
            "expected '<pypi|cargo|npm>:<pkg>>=<version>'"
        )
    eco, pkg, target = match.group(1), match.group(2), match.group(3)
    locked = locks.get(eco, {}).get(normalize_pkg(eco, pkg))
    if locked is None:
        return f"package '{pkg}' not found in {eco} lockfile"
    if version_key(locked) >= version_key(target):
        return f"condition met ({eco}:{pkg} is {locked} >= {target}); remove workaround"
    return None


def check_entries(
    entries: list[dict[str, object]],
    locks: dict[str, dict[str, str]],
    existing_paths: set[str] | None = None,
    file_texts: dict[str, str] | None = None,
) -> list[dict[str, str]]:
    """Return violations for schema gaps, decoy paths, dates, or met predicates."""
    problems: list[dict[str, str]] = []
    for entry in entries:
        wid = str(entry.get("id") or "<unnamed>")
        rel_path = str(entry.get("path") or "")
        owner = str(entry.get("owner") or "")
        issue = str(entry.get("issue") or "")
        cond = str(entry.get("remove_when") or "")
        if not rel_path or not owner or not ISSUE_URL_RE.match(issue):
            problems.append(
                {
                    "id": wid,
                    "reason": (
                        "requires path, owner, and full "
                        "https://<host>/<org>/<ref> issue URL"
                    ),
                }
            )
            continue
        reason = _check_path_and_citation(
            entry, existing_paths, file_texts
        ) or _check_condition(entry, owner, cond, locks)
        if reason is not None:
            problems.append({"id": wid, "reason": reason})
    return problems


def _parse_args(argv: list[str] | None) -> tuple[pathlib.Path, pathlib.Path]:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "positional",
        nargs="*",
        help="optional positional [repo [manifest]] paths",
    )
    parser.add_argument(
        "--root",
        type=pathlib.Path,
        help="repository root (default: current directory)",
    )
    parser.add_argument(
        "--manifest",
        type=pathlib.Path,
        help="workarounds TOML path (default: <root>/.github/workarounds.toml)",
    )
    parsed = parser.parse_args(argv)
    pos: list[str] = parsed.positional
    if parsed.root is not None:
        repo = parsed.root.resolve()
    elif pos:
        repo = pathlib.Path(pos[0]).resolve()
    else:
        repo = pathlib.Path.cwd().resolve()
    if parsed.manifest is not None:
        manifest = parsed.manifest.resolve()
    elif len(pos) > 1:
        manifest = pathlib.Path(pos[1]).resolve()
    else:
        manifest = (repo / DEFAULT_MANIFEST).resolve()
    return (repo, manifest)


def main(argv: list[str] | None = None) -> int:
    """Validate ``.github/workarounds.toml`` and print a JSON report."""
    repo, manifest = _parse_args(argv)
    if not manifest.is_file():
        print(json.dumps({"ok": True, "checked": 0, "problems": []}))
        return 0
    try:
        entries = parse_workarounds(manifest.read_text(encoding="utf-8"))
        locks = load_locks(repo)
    except (OSError, tomllib.TOMLDecodeError, json.JSONDecodeError, TypeError) as exc:
        problem = {"id": "<manifest>", "reason": str(exc)}
        print(json.dumps({"ok": False, "checked": 0, "problems": [problem]}))
        return 1
    existing: set[str] = set()
    texts: dict[str, str] = {}
    for entry in entries:
        raw_p = str(entry.get("path") or "")
        if not raw_p:
            continue
        cand = (repo / raw_p).resolve()
        if cand.is_relative_to(repo) and cand.is_file():
            existing.add(raw_p)
            texts[raw_p] = cand.read_text(encoding="utf-8", errors="replace")
    problems = check_entries(
        entries,
        locks,
        existing_paths=existing,
        file_texts=texts,
    )
    if problems and os.environ.get("GITHUB_ACTIONS") == "true":
        rel_manifest = (
            manifest.relative_to(repo).as_posix()
            if manifest.is_relative_to(repo)
            else manifest.as_posix()
        )
        for item in problems:
            print(
                f"::error file={rel_manifest}::{item['id']}: {item['reason']}",
                file=sys.stderr,
            )
    print(
        json.dumps({"ok": not problems, "checked": len(entries), "problems": problems})
    )
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
