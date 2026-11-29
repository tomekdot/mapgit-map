# Contributing

Thanks for improving the map. Everything is reviewed as a pull request, just
like source code.

## Workflow

1. Fork this repository and create a branch from `main`.
2. Change `map/map-snapshot.json`. Either edit the JSON directly or open the
   map in the ManiaPlanet editor, use the MapGit plugin, and export the
   snapshot (`F5` saves a base; the Pull Requests tab creates a PR file).
   Keep `uid` stable — it identifies the map.
3. Validate locally before pushing:

   ```bash
   python scripts/validate_snapshot.py --base map/base-snapshot.json map/map-snapshot.json
   python -m pytest -q
   ```

4. Open a pull request. Describe what changed and which test map you used.
   CI will schema-check the snapshot and print a structural diff against the
   baseline. A PR with a malformed snapshot is blocked.
5. The maintainer (`@tomekdot`) reviews and approves. After merge, the snapshot
   on `main` is the accepted map; the maintainer exports the `.Map.Gbx`.

## Rules

- Never commit a binary `.Map.Gbx` as the source of truth. Attach it only to a
  release after a merge.
- Do not change the `uid` unless the map identity itself changes.
- Keep coordinates as integers and directions in `0..3`.
- Test merge/apply only on a new empty map named `MapGit PR Test`, never on a
  live working map.
- One clean commit per PR is preferred; use `git commit --amend` and a
  force-push on your own fork branch instead of stacking fixup commits.
- Keep code, docs and PR text in English.
