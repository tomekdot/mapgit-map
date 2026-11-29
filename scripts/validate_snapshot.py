#!/usr/bin/env python3
"""Validate a MapGit snapshot and print a structural diff against a base."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load(path: str) -> Any:
    """Read a JSON snapshot from disk."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc


def is_int(value: Any) -> bool:
    """Accept ints but not bools (bool is an int subclass in Python)."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value: Any) -> bool:
    """Accept int/float but not bool."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def block_key(block: dict[str, Any]) -> tuple[int, int, int]:
    """Grid key for a block."""
    return (block["x"], block["y"], block["z"])


def item_key(item: dict[str, Any]) -> tuple[float, float, float]:
    """Position key for an item, rounded to 0.1 m like the plugin."""
    return (
        round(item["px"], 1),
        round(item["py"], 1),
        round(item["pz"], 1),
    )


def validate(snapshot: Any) -> list[str]:
    """Return a list of schema errors; empty means the snapshot is valid."""
    if not isinstance(snapshot, dict):
        return ["root must be a JSON object"]
    errors: list[str] = []
    for key in ("name", "uid", "blocks", "items"):
        if key not in snapshot:
            errors.append(f"missing key: {key}")
    if errors:
        return errors
    if not isinstance(snapshot["name"], str) or not snapshot["name"].strip():
        errors.append("name must be a non-empty string")
    if not isinstance(snapshot["uid"], str) or not snapshot["uid"].strip():
        errors.append("uid must be a non-empty string")
    for section in ("blocks", "items"):
        if not isinstance(snapshot[section], list):
            errors.append(f"{section} must be an array")
    if errors:
        return errors

    seen_blocks: set[tuple[int, int, int]] = set()
    for index, block in enumerate(snapshot["blocks"]):
        prefix = f"blocks[{index}]"
        if not isinstance(block, dict):
            errors.append(f"{prefix} must be an object")
            continue
        if not isinstance(block.get("name"), str) or not block["name"].strip():
            errors.append(f"{prefix}.name must be a non-empty string")
        for axis in ("x", "y", "z"):
            if not is_int(block.get(axis)):
                errors.append(f"{prefix}.{axis} must be an integer")
        if not is_int(block.get("dir")) or not 0 <= block["dir"] <= 3:
            errors.append(f"{prefix}.dir must be 0..3")
        if not is_int(block.get("flags")) or block["flags"] < 0:
            errors.append(f"{prefix}.flags must be a non-negative integer")
        if all(is_int(block.get(axis)) for axis in ("x", "y", "z")):
            key = block_key(block)
            if key in seen_blocks:
                errors.append(f"{prefix} duplicates coordinate {key}")
            seen_blocks.add(key)

    seen_items: set[tuple[float, float, float]] = set()
    for index, item in enumerate(snapshot["items"]):
        prefix = f"items[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue
        if not isinstance(item.get("name"), str) or not item["name"].strip():
            errors.append(f"{prefix}.name must be a non-empty string")
        for axis in ("px", "py", "pz"):
            if not is_number(item.get(axis)):
                errors.append(f"{prefix}.{axis} must be a number")
        if all(is_number(item.get(axis)) for axis in ("px", "py", "pz")):
            key = item_key(item)
            if key in seen_items:
                errors.append(f"{prefix} duplicates position {key}")
            seen_items.add(key)
    return errors


def structural_diff(base: dict[str, Any], head: dict[str, Any]) -> list[str]:
    """Return git-style +/-/~ lines describing the structural change."""
    lines: list[str] = []
    base_blocks = {block_key(b): b["name"] for b in base["blocks"]}
    head_blocks = {block_key(b): b["name"] for b in head["blocks"]}
    for key in sorted(set(head_blocks) - set(base_blocks)):
        lines.append(f"+ block: {head_blocks[key]} @ {key}")
    for key in sorted(set(base_blocks) - set(head_blocks)):
        lines.append(f"- block: {base_blocks[key]} @ {key}")
    for key in sorted(set(base_blocks) & set(head_blocks)):
        if base_blocks[key] != head_blocks[key]:
            lines.append(f"~ block: {base_blocks[key]} -> {head_blocks[key]} @ {key}")
    base_items = {item_key(i): i["name"] for i in base["items"]}
    head_items = {item_key(i): i["name"] for i in head["items"]}
    for key in sorted(set(head_items) - set(base_items)):
        lines.append(f"+ item: {head_items[key]} @ {key}")
    for key in sorted(set(base_items) - set(head_items)):
        lines.append(f"- item: {base_items[key]} @ {key}")
    for key in sorted(set(base_items) & set(head_items)):
        if base_items[key] != head_items[key]:
            lines.append(f"~ item: {base_items[key]} -> {head_items[key]} @ {key}")
    return lines


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="path to map-snapshot.json")
    parser.add_argument("--base", help="baseline snapshot to diff against")
    args = parser.parse_args()

    try:
        snapshot = load(args.snapshot)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = validate(snapshot)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(
        "snapshot OK: "
        f"{len(snapshot['blocks'])} blocks, {len(snapshot['items'])} items"
    )

    if args.base:
        try:
            base = load(args.base)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        errors = validate(base)
        if errors:
            for error in errors:
                print(f"ERROR: base: {error}", file=sys.stderr)
            return 1
        lines = structural_diff(base, snapshot)
        print(f"structural diff vs {args.base}: {len(lines)} change(s)")
        for line in lines:
            print(f"  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
