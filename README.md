# hyrox-et-vivenu-processor-version

Minimum-version pointer for the **HYROX Vivenu Processor** force-upgrade gate.

The app reads `version.csv` on startup (see `vv_converter/version_gate.py`). It is
a two-column key/value file:

| key | value |
|-----|-------|
| `min_version` | the lowest version allowed to run (blank = gate disabled) |
| `download_url` | where blocked users are sent to update |

**Do not hand-edit `min_version` casually.** The app's release workflow
(`update-version-pointer` job) rewrites this file automatically on every `v*`
tag, setting `min_version` to the version just released — so every release
becomes mandatory for older builds with nothing to update by hand.

Current state: `min_version` is 5.1.15, so the gate is **on**: builds older
than 5.1.15 are asked to update. Each tagged release raises it. The gate
fail-opens: if this file is ever unreachable, the app runs normally.

## CI

CI (`.github/workflows/ci.yml`, job `version-csv`) checks `version.csv` on
every pull request and every push to `main`: one `min_version,X.Y.Z` line, then
one `download_url` line with the app's releases URL, LF line endings, a final
newline and nothing else. An empty value (`min_version,`) also passes: the app
reads it as no minimum, the emergency switch for the force-upgrade check. The
check is `scripts/check_version_csv.py` (standard library only), with its tests
beside it.
