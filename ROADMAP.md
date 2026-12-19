# hyrox-et-vivenu-processor-version — Roadmap

**Last updated**: 2026-12-20 (CI checks the format of version.csv)

_Draft by Claude from this repository. Not yet reviewed by the owner._

This repository holds the minimum-version pointer that the HYROX Vivenu Processor reads at start-up.
It now requires **5.1.15** or later. The README still says the check is switched off, which is out of date.

## Where this stands today

| | |
|---|---|
| **Owner** | Sven |
| **Status** | active |
| **Files** | `version.csv` (`min_version`, `download_url`), `README.md`, `renovate.json` (dependency update settings) |
| **Points at** | 5.1.15 (commit `fbb58cb`, 2026-12-07) |

## Done

- **2026-09-10** — pointer created (commit `5eddd39`); first minimum, 5.1.0 (`e64e7a4`)
- **2026-12-07** — latest minimum, 5.1.15 (`fbb58cb`)
- **2026-12-13** — dependency update settings added (PR #1)
- **2026-12-20** — CI checks the format of `version.csv` on every pull request and push

## Next

- Update the "Current state" paragraph in the README. New app releases rewrite `version.csv` themselves

## Open questions for the owner

1. The minimum has been held back by hand before (`be174f5`, `58ad3dc`). Should every release stay mandatory by default, as the README says?
