"""Tests for check_workarounds: planted failures and clean controls."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import check_workarounds as cw

if TYPE_CHECKING:
    import pathlib

    import pytest


def _write(root: pathlib.Path, rel: str, content: str) -> pathlib.Path:
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


def test_missing_manifest_exits_cleanly(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cw.main(["--root", str(tmp_path)]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"ok": True, "checked": 0, "problems": []}


def test_unmet_uv_lock_predicate_passes_then_met_predicate_fails(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write(
        tmp_path,
        "src/validator.py",
        "# workaround vcspull-daemon-url-schemes\nx = 1\n",
    )
    _write(
        tmp_path,
        "uv.lock",
        '[[package]]\nname = "libvcs"\nversion = "0.48.0"\n',
    )
    _write(
        tmp_path,
        ".github/workarounds.toml",
        "[[workaround]]\n"
        'id = "vcspull-daemon-url-schemes"\n'
        'path = "src/validator.py"\n'
        'owner = "libvcs"\n'
        'issue = "https://github.com/vcs-python/libvcs/issues/546"\n'
        'remove_when = "pypi:libvcs>=0.49.0"\n',
    )
    assert cw.main(["--root", str(tmp_path)]) == 0
    ok_payload = json.loads(capsys.readouterr().out)
    assert ok_payload["ok"] is True
    assert ok_payload["checked"] == 1

    _write(
        tmp_path,
        "uv.lock",
        '[[package]]\nname = "libvcs"\nversion = "0.49.0"\n',
    )
    assert cw.main([str(tmp_path)]) == 1
    fail_payload = json.loads(capsys.readouterr().out)
    assert fail_payload["ok"] is False
    assert "condition met" in fail_payload["problems"][0]["reason"]


def test_version_ordering_and_normalization() -> None:
    assert (
        cw.version_key("0.49.0.dev1")
        < cw.version_key("0.49.0a1")
        < cw.version_key("0.49.0b2")
        < cw.version_key("0.49.0-rc.1")
        < cw.version_key("0.49.0")
        < cw.version_key("0.49.0.post1")
    )
    assert cw.version_key("1.2") == cw.version_key("1.2.0")
    assert cw.normalize_pkg("pypi", "My_Pkg.Name") == "my-pkg-name"
    assert cw.normalize_pkg("cargo", "Serde_JSON") == "serde_json"
    assert cw.normalize_pkg("npm", "@scope/pkg") == "@scope/pkg"


def test_cargo_pnpm_npm_and_package_json_locks(tmp_path: pathlib.Path) -> None:
    _write(
        tmp_path,
        "Cargo.lock",
        '[[package]]\nname = "serde"\nversion = "1.0.210"\n'
        '[[package]]\nname = "serde"\nversion = "1.0.195"\n',
    )
    _write(
        tmp_path,
        "pnpm-lock.yaml",
        "packages:\n  '@types/node@22.5.0':\n    resolution: {}\n",
    )
    locks = cw.load_locks(tmp_path)
    assert locks["cargo"]["serde"] == "1.0.195"
    assert locks["npm"]["@types/node"] == "22.5.0"

    npm_dir = tmp_path / "npm_proj"
    _write(
        npm_dir,
        "package-lock.json",
        json.dumps(
            {
                "packages": {
                    "": {"name": "demo"},
                    "node_modules/vitest": {"version": "3.1.2"},
                }
            }
        ),
    )
    assert cw.load_locks(npm_dir)["npm"]["vitest"] == "3.1.2"

    exact_dir = tmp_path / "exact_proj"
    _write(
        exact_dir,
        "package.json",
        json.dumps({"devDependencies": {"oxlint": "0.16.4", "vite": "^6.0.0"}}),
    )
    exact_locks = cw.load_locks(exact_dir)["npm"]
    assert exact_locks == {"oxlint": "0.16.4"}


def test_rejects_dates_doc_paths_missing_citations_and_lockfile_issue_only(
    tmp_path: pathlib.Path,
) -> None:
    _write(tmp_path, "src/clean.py", "x = 1\n")
    _write(tmp_path, "README.md", "vcspull-doc\n")
    _write(tmp_path, "src/cited.py", "# see https://github.com/org/repo/issues/1\n")
    _write(tmp_path, "uv.lock", '[[package]]\nname = "foo"\nversion = "1.0.0"\n')

    entries: list[dict[str, object]] = [
        {
            "id": "bad-date",
            "path": "src/cited.py",
            "owner": "foo",
            "issue": "https://github.com/org/repo/issues/1",
            "remove_when": "2027-01-01",
        },
        {
            "id": "vcspull-doc",
            "path": "README.md",
            "owner": "foo",
            "issue": "https://github.com/org/repo/issues/1",
            "remove_when": "pypi:foo>=2.0.0",
        },
        {
            "id": "uncited",
            "path": "src/clean.py",
            "owner": "foo",
            "issue": "https://github.com/org/repo/issues/1",
            "remove_when": "pypi:foo>=2.0.0",
        },
        {
            "id": "lock-owner-evasion",
            "path": "src/cited.py",
            "owner": "foo",
            "issue": "https://github.com/org/repo/issues/1",
            "issue_only": True,
            "reason_no_lock": "pretending foo has no lockfile",
        },
        {
            "id": "valid-external-tool",
            "path": "src/cited.py",
            "owner": "tmux",
            "issue": "https://github.com/org/repo/issues/1",
            "issue_only": True,
            "reason_no_lock": "External C binary checked at runtime",
        },
    ]
    locks = cw.load_locks(tmp_path)
    existing = {"src/clean.py", "README.md", "src/cited.py"}
    texts = {p: (tmp_path / p).read_text(encoding="utf-8") for p in existing}
    problems = cw.check_entries(
        entries, locks, existing_paths=existing, file_texts=texts
    )
    by_id = {item["id"]: item["reason"] for item in problems}
    assert set(by_id) == {"bad-date", "vcspull-doc", "uncited", "lock-owner-evasion"}
    assert "calendar dates" in by_id["bad-date"]
    assert "documentation" in by_id["vcspull-doc"]
    assert "contains neither" in by_id["uncited"]
    assert "present in lockfiles" in by_id["lock-owner-evasion"]


def test_github_actions_annotation_and_escape_path(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write(tmp_path / "outside.py", "escape", "# escape-id\n")
    repo = tmp_path / "repo"
    _write(
        repo,
        ".github/workarounds.toml",
        "[[workaround]]\n"
        'id = "escape-id"\n'
        'path = "../outside.py"\n'
        'owner = "tmux"\n'
        'issue = "https://github.com/tmux/tmux/issues/1"\n'
        "issue_only = true\n"
        'reason_no_lock = "external"\n',
    )
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert cw.main(["--root", str(repo)]) == 1
    captured = capsys.readouterr()
    assert "::error file=.github/workarounds.toml::escape-id:" in captured.err
    assert json.loads(captured.out)["ok"] is False
