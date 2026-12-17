"""Tests for build/install.py -- autoMode settings.json merge and Claude user rules sync.

Exercises: multi-section scoped merge (`allow`, `soft_deny`, etc.) with user
entries and untouched sections preserved, survival of Claude Code's built-in
rules via per-section `$defaults` splice sentinels, idempotent re-install,
retraction of stale rules (including legacy soft_deny-only axiom state),
reversible uninstall, `dist/*-claude/rules/**/*.md` sync into `~/.claude/rules/aops/<plugin>/`,
and hard-error validation paths.
"""

import json
import sys
from pathlib import Path

import pytest

from build.install import (
    DEFAULTS_SENTINEL,
    InstallError,
    install_automode,
    install_rules,
    main,
    uninstall_automode,
    uninstall_rules,
)


def _write_automode_json(dist_root: Path, plugin: str, sections: dict) -> None:
    """Write sections the way the build ships them: a settings fragment with
    "$defaults" first in each section."""
    plugin_dir = dist_root / f"{plugin}-claude"
    plugin_dir.mkdir(parents=True, exist_ok=True)
    payload = {"autoMode": {k: [DEFAULTS_SENTINEL, *v] for k, v in sections.items()}}
    (plugin_dir / "auto-mode.json").write_text(json.dumps(payload), encoding="utf-8")


def _paths(tmp_path: Path) -> tuple[Path, Path, Path]:
    return tmp_path / "dist", tmp_path / "settings.json", tmp_path / "state.json"


ALLOW_A = "Internal-Org PR Lifecycle: allow internal PR retargeting."
SOFT_A = "Guard & Check Bypass: deny --no-verify."
SOFT_B = "No Shell Polling Loops: deny while/sleep polling."


def test_install_merges_allow_and_soft_deny_into_empty_settings(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})

    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["allow"] == [DEFAULTS_SENTINEL, ALLOW_A]
    assert settings["autoMode"]["soft_deny"] == [DEFAULTS_SENTINEL, SOFT_A]


def test_install_gathers_and_deduplicates_across_multiple_plugins(tmp_path):
    """Curated rules come from whichever plugin(s) ship auto-mode.json,
    deduplicated in declaration order."""
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "alpha", {"soft_deny": [SOFT_A, SOFT_B]})
    _write_automode_json(dist_root, "beta", {"allow": [ALLOW_A], "soft_deny": [SOFT_B]})

    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["allow"] == [DEFAULTS_SENTINEL, ALLOW_A]
    assert settings["autoMode"]["soft_deny"] == [DEFAULTS_SENTINEL, SOFT_A, SOFT_B]


def test_install_preserves_user_entries_and_untouched_automode_sections(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})
    settings_path.write_text(
        json.dumps(
            {
                "autoMode": {
                    "soft_deny": ["users-own-rule: hand-written by the user"],
                    "hard_deny": ["rm -rf /"],
                    "environment": [DEFAULTS_SENTINEL, "**Organization**: Example"],
                },
                "someOtherTopLevelKey": {"untouched": True},
            }
        )
    )

    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert "users-own-rule: hand-written by the user" in settings["autoMode"]["soft_deny"]
    assert SOFT_A in settings["autoMode"]["soft_deny"]
    assert ALLOW_A in settings["autoMode"]["allow"]
    assert settings["autoMode"]["hard_deny"] == ["rm -rf /"]
    assert settings["autoMode"]["environment"] == [DEFAULTS_SENTINEL, "**Organization**: Example"]
    assert settings["someOtherTopLevelKey"] == {"untouched": True}


def test_install_is_idempotent(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A, SOFT_B]})

    install_automode(dist_root, settings_path, state_path)
    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["allow"] == [DEFAULTS_SENTINEL, ALLOW_A]
    assert settings["autoMode"]["soft_deny"] == [DEFAULTS_SENTINEL, SOFT_A, SOFT_B]


def test_install_retracts_stale_entries_and_legacy_axiom_slogans(tmp_path):
    """Re-installing retracts previously owned entries -- including legacy
    1-line axiom slogans recorded by older installer versions."""
    dist_root, settings_path, state_path = _paths(tmp_path)
    legacy_slogan = "excellence: Excellence is the standard; compliance is the floor."
    settings_path.write_text(
        json.dumps(
            {
                "autoMode": {
                    "soft_deny": [DEFAULTS_SENTINEL, "user-rule", legacy_slogan],
                }
            }
        )
    )
    state_path.write_text(json.dumps({"soft_deny": [legacy_slogan]}))
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})

    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["soft_deny"] == [DEFAULTS_SENTINEL, "user-rule", SOFT_A]
    assert settings["autoMode"]["allow"] == [DEFAULTS_SENTINEL, ALLOW_A]


def test_install_splices_defaults_sentinel_per_written_section_and_reports_it(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})

    message = install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["allow"][0] == DEFAULTS_SENTINEL
    assert settings["autoMode"]["soft_deny"][0] == DEFAULTS_SENTINEL
    assert DEFAULTS_SENTINEL in message


def test_install_does_not_duplicate_sentinel_or_record_it_as_owned(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})

    install_automode(dist_root, settings_path, state_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A, SOFT_B]})
    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["allow"].count(DEFAULTS_SENTINEL) == 1
    assert settings["autoMode"]["soft_deny"].count(DEFAULTS_SENTINEL) == 1
    state = json.loads(state_path.read_text())
    assert DEFAULTS_SENTINEL not in state["allow"]
    assert DEFAULTS_SENTINEL not in state["soft_deny"]


def test_install_drops_section_when_all_aops_entries_withdrawn_and_no_user_entries(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})
    install_automode(dist_root, settings_path, state_path)

    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})
    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert "allow" not in settings["autoMode"]
    assert settings["autoMode"]["soft_deny"] == [DEFAULTS_SENTINEL, SOFT_A]


def test_install_leaves_relocated_sentinel_where_user_put_it(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})
    settings_path.write_text(
        json.dumps({"autoMode": {"soft_deny": ["users-own-rule: first", DEFAULTS_SENTINEL]}})
    )

    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"]["soft_deny"] == [
        "users-own-rule: first",
        DEFAULTS_SENTINEL,
        SOFT_A,
    ]


def test_install_restores_deleted_sentinel_and_reports_it(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})
    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    settings["autoMode"]["soft_deny"] = [
        e for e in settings["autoMode"]["soft_deny"] if e != DEFAULTS_SENTINEL
    ]
    settings_path.write_text(json.dumps(settings))

    message = install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert DEFAULTS_SENTINEL in settings["autoMode"]["soft_deny"]
    assert DEFAULTS_SENTINEL in message


def test_install_writes_only_declared_automode_sections(tmp_path):
    """Undeclared sections (`hard_deny`, `environment`) are never created."""
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})

    install_automode(dist_root, settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert list(settings["autoMode"]) == ["allow", "soft_deny"]


def test_install_no_automode_files_is_not_an_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    dist_root.mkdir()

    message = install_automode(dist_root, settings_path, state_path)

    assert "nothing to merge" in message
    assert not settings_path.exists()
    assert not state_path.exists()


def test_install_missing_dist_root_is_not_an_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)

    message = install_automode(dist_root, settings_path, state_path)

    assert "nothing to merge" in message


def test_uninstall_removes_owned_entries_across_sections_and_keeps_user_entries(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})
    settings_path.write_text(json.dumps({"autoMode": {"soft_deny": ["users-own-rule: kept"]}}))

    install_automode(dist_root, settings_path, state_path)
    uninstall_automode(settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert "allow" not in settings["autoMode"]
    assert settings["autoMode"]["soft_deny"] == [DEFAULTS_SENTINEL, "users-own-rule: kept"]
    assert not state_path.exists()


def test_uninstall_drops_empty_automode_key_entirely(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})
    install_automode(dist_root, settings_path, state_path)

    uninstall_automode(settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert "autoMode" not in settings


def test_uninstall_preserves_untouched_sections(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"allow": [ALLOW_A], "soft_deny": [SOFT_A]})
    settings_path.write_text(json.dumps({"autoMode": {"hard_deny": ["rm -rf /"]}}))

    install_automode(dist_root, settings_path, state_path)
    uninstall_automode(settings_path, state_path)

    settings = json.loads(settings_path.read_text())
    assert settings["autoMode"] == {"hard_deny": ["rm -rf /"]}


def test_uninstall_is_idempotent(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})
    install_automode(dist_root, settings_path, state_path)

    uninstall_automode(settings_path, state_path)
    message = uninstall_automode(settings_path, state_path)

    assert "nothing to remove" in message


def test_malformed_settings_json_is_hard_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})
    settings_path.write_text("{not valid json")

    with pytest.raises(InstallError, match="settings.json"):
        install_automode(dist_root, settings_path, state_path)


def test_malformed_state_file_is_hard_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})
    state_path.write_text("{not valid json")

    with pytest.raises(InstallError, match="install state"):
        install_automode(dist_root, settings_path, state_path)


def test_unknown_automode_section_is_hard_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"softDeny": [SOFT_A]})

    with pytest.raises(InstallError, match="unknown autoMode section"):
        install_automode(dist_root, settings_path, state_path)


def test_shipped_sentinel_is_never_recorded_as_owned(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [SOFT_A]})

    install_automode(dist_root, settings_path, state_path)

    assert json.loads(state_path.read_text())["soft_deny"] == [SOFT_A]


def test_automode_json_without_automode_key_is_hard_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    plugin_dir = dist_root / "ida-claude"
    plugin_dir.mkdir(parents=True)
    (plugin_dir / "auto-mode.json").write_text(json.dumps({"soft_deny": [SOFT_A]}))

    with pytest.raises(InstallError, match="malformed"):
        install_automode(dist_root, settings_path, state_path)


def test_non_string_entry_in_automode_json_is_hard_error(tmp_path):
    dist_root, settings_path, state_path = _paths(tmp_path)
    _write_automode_json(dist_root, "ida", {"soft_deny": [123]})

    with pytest.raises(InstallError, match="non-empty string"):
        install_automode(dist_root, settings_path, state_path)


def test_uninstall_malformed_state_file_is_hard_error(tmp_path):
    _, settings_path, state_path = _paths(tmp_path)
    state_path.write_text("{not valid json")

    with pytest.raises(InstallError, match="install state"):
        uninstall_automode(settings_path, state_path)


def _write_claude_rule(dist_root: Path, plugin: str, relpath: str, content: str) -> None:
    rule_path = dist_root / f"{plugin}-claude" / "rules" / relpath
    rule_path.parent.mkdir(parents=True, exist_ok=True)
    rule_path.write_text(content, encoding="utf-8")


def _rules_paths(tmp_path: Path) -> tuple[Path, Path, Path]:
    return tmp_path / "dist", tmp_path / "rules", tmp_path / ".aops-rules-state.json"


def test_install_rules_syncs_claude_rules_and_preserves_user_rules_and_settings(tmp_path):
    dist_root, rules_dir, state_path = _rules_paths(tmp_path)
    _write_claude_rule(dist_root, "crew", "rule-a.md", "# Rule A\n")
    _write_claude_rule(dist_root, "crew", "nested/rule-b.md", "# Rule B\n")
    # agy rules live inside the agy plugin dir and must not be synced to ~/.claude/rules/
    agy_rule = dist_root / "crew-agy" / "rules" / "agy-only.md"
    agy_rule.parent.mkdir(parents=True)
    agy_rule.write_text("# Agy Only\n", encoding="utf-8")

    rules_dir.mkdir(parents=True)
    user_rule = rules_dir / "user-custom.md"
    user_rule.write_text("# User Rule\n", encoding="utf-8")
    settings_path = tmp_path / "settings.json"

    message = install_rules(dist_root, rules_dir, state_path)

    assert "synced 2 aops rule(s)" in message
    assert (rules_dir / "aops" / "crew" / "rule-a.md").read_text(encoding="utf-8") == "# Rule A\n"
    assert (rules_dir / "aops" / "crew" / "nested" / "rule-b.md").read_text(
        encoding="utf-8"
    ) == "# Rule B\n"
    assert not (rules_dir / "aops" / "crew" / "agy-only.md").exists()
    assert user_rule.read_text(encoding="utf-8") == "# User Rule\n"
    assert not settings_path.exists()
    assert json.loads(state_path.read_text(encoding="utf-8")) == {
        "rules": ["aops/crew/nested/rule-b.md", "aops/crew/rule-a.md"]
    }


def test_install_rules_retracts_stale_rules_and_preserves_user_files_under_aops(tmp_path):
    dist_root, rules_dir, state_path = _rules_paths(tmp_path)
    _write_claude_rule(dist_root, "crew", "keep.md", "# Keep\n")
    _write_claude_rule(dist_root, "crew", "drop.md", "# Drop\n")
    install_rules(dist_root, rules_dir, state_path)

    user_under_aops = rules_dir / "aops" / "crew" / "handwritten.md"
    user_under_aops.write_text("# Custom\n", encoding="utf-8")

    (dist_root / "crew-claude" / "rules" / "drop.md").unlink()
    install_rules(dist_root, rules_dir, state_path)

    assert (rules_dir / "aops" / "crew" / "keep.md").is_file()
    assert not (rules_dir / "aops" / "crew" / "drop.md").exists()
    assert user_under_aops.read_text(encoding="utf-8") == "# Custom\n"
    assert json.loads(state_path.read_text(encoding="utf-8")) == {"rules": ["aops/crew/keep.md"]}


def test_uninstall_rules_removes_only_managed_rules_and_is_idempotent(tmp_path):
    dist_root, rules_dir, state_path = _rules_paths(tmp_path)
    _write_claude_rule(dist_root, "crew", "rule-a.md", "# Rule A\n")
    install_rules(dist_root, rules_dir, state_path)

    user_rule = rules_dir / "user-custom.md"
    user_rule.write_text("# User Rule\n", encoding="utf-8")

    msg1 = uninstall_rules(rules_dir, state_path)
    assert "removed 1 aops rule(s)" in msg1
    assert not (rules_dir / "aops").exists()
    assert not state_path.exists()
    assert user_rule.read_text(encoding="utf-8") == "# User Rule\n"

    msg2 = uninstall_rules(rules_dir, state_path)
    assert "nothing to remove" in msg2


def test_install_rules_rejects_malformed_state_file(tmp_path):
    dist_root, rules_dir, state_path = _rules_paths(tmp_path)
    state_path.write_text(json.dumps({"rules": "not-a-list"}), encoding="utf-8")

    with pytest.raises(InstallError, match="expected list"):
        install_rules(dist_root, rules_dir, state_path)

    with pytest.raises(InstallError, match="expected list"):
        uninstall_rules(rules_dir, state_path)


def test_cli_install_and_uninstall_syncs_rules_without_touching_settings_json(
    tmp_path, monkeypatch
):
    dist_root = tmp_path / "dist"
    settings_path = tmp_path / "claude" / "settings.json"
    state_path = tmp_path / "claude" / ".aops-automode-state.json"
    _write_claude_rule(dist_root, "crew", "rule-a.md", "# Rule A\n")

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "build.install",
            "install",
            "--dist-root",
            str(dist_root),
            "--settings-path",
            str(settings_path),
            "--state-path",
            str(state_path),
        ],
    )
    assert main() == 0
    assert (tmp_path / "claude" / "rules" / "aops" / "crew" / "rule-a.md").is_file()
    assert not settings_path.exists()

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "build.install",
            "uninstall",
            "--settings-path",
            str(settings_path),
            "--state-path",
            str(state_path),
        ],
    )
    assert main() == 0
    assert not (tmp_path / "claude" / "rules" / "aops").exists()
