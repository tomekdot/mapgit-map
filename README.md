# MapGit Open Source Map

A ManiaPlanet 4 map maintained the same way as a git project. The source of
truth is a **text snapshot** (`map/map-snapshot.json`), not the binary
`.Map.Gbx`. Contributors change the snapshot, open a pull request, CI validates
it, and the maintainer approves before anything reaches `main`. After a merge,
the maintainer exports the accepted map from the editor and attaches the
`.Map.Gbx` to the release.

## Why a JSON snapshot?

`.Map.Gbx` is binary — a text diff cannot show what actually changed. The
snapshot stores blocks (grid coordinates, direction, flags) and items
(positions), which can be diffed, merged and reviewed like source code. The
MapGit Openplanet plugin (`C:/Users/tomekdot/Openplanet4/Plugins/map-git`) can
read/write the same shape and apply merged blocks back into the editor.

Snapshot contract:

```json
{
  "name": "Map name",
  "uid": "stable-map-id",
  "blocks": [{"name": "BlockModelName", "x": 0, "y": 0, "z": 0, "dir": 0, "flags": 0}],
  "items": [{"name": "Item.Item.gbx", "px": 0.0, "py": 0.0, "pz": 0.0}]
}
```

## Repository layout

- `map/map-snapshot.json` — current proposed/accepted snapshot (the file to edit).
- `map/base-snapshot.json` — baseline used by CI to show a structural diff.
- `scripts/validate_snapshot.py` — schema + duplicate + diff checker (stdlib only).
- `.github/workflows/validate.yml` — CI gate on every PR.
- `.github/CODEOWNERS` — maintainer review ownership.

## Quick start for contributors

```bash
python scripts/validate_snapshot.py --base map/base-snapshot.json map/map-snapshot.json
python -m pytest -q
```

Then open a PR describing what changed. See `CONTRIBUTING.md`.

## Releasing the map

Only after a PR is approved and merged to `main`: open the map in the
ManiaPlanet editor, use MapGit → Pull Requests → apply `main` to a fresh test
map, verify it, then export/attach the resulting `.Map.Gbx` to a GitHub release.
Never run merge/apply on a live working map.
