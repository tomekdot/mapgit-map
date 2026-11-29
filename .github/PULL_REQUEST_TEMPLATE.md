## What changed

Describe the map change in plain language (new section, item placement,
lighting, fix, ...).

## Snapshot diff

Paste the output of:

```bash
python scripts/validate_snapshot.py --base map/base-snapshot.json map/map-snapshot.json
```

## Checks

- [ ] `python scripts/validate_snapshot.py --base map/base-snapshot.json map/map-snapshot.json` passes
- [ ] `python -m pytest -q` passes
- [ ] Verified on a fresh empty test map named `MapGit PR Test` (never on a live map)
- [ ] `uid` unchanged (unless the map identity itself changed)

## Notes for the maintainer

Anything risky or worth knowing before approving.
