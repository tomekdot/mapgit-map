"""Tests for the snapshot validator used by CI."""

from scripts.validate_snapshot import structural_diff, validate


def snapshot() -> dict:
    """A minimal valid snapshot."""
    return {
        "name": "Test map",
        "uid": "TEST-001",
        "blocks": [{"name": "Road", "x": 0, "y": 0, "z": 0, "dir": 0, "flags": 0}],
        "items": [],
    }


def test_valid_snapshot_has_no_errors():
    assert validate(snapshot()) == []


def test_missing_uid_is_rejected():
    data = snapshot()
    del data["uid"]
    assert any("uid" in error for error in validate(data))


def test_duplicate_block_coordinate_is_rejected():
    data = snapshot()
    data["blocks"].append(dict(data["blocks"][0]))
    assert any("duplicates coordinate" in error for error in validate(data))


def test_bad_direction_is_rejected():
    data = snapshot()
    data["blocks"][0]["dir"] = 9
    assert any("dir must be 0..3" in error for error in validate(data))


def test_bad_item_position_is_rejected():
    data = snapshot()
    data["items"] = [{"name": "Boost", "px": "x", "py": 0, "pz": 0}]
    assert any("px must be a number" in error for error in validate(data))


def test_structural_diff_reports_add_remove_modify():
    base = snapshot()
    head = snapshot()
    head["blocks"][0]["name"] = "Platform"
    head["blocks"].append(
        {"name": "Boost", "x": 1, "y": 0, "z": 1, "dir": 0, "flags": 0}
    )
    lines = structural_diff(base, head)
    assert any(line.startswith("+ block:") for line in lines)
    assert any(line.startswith("~ block:") for line in lines)
    assert not any(line.startswith("- block:") for line in lines)
