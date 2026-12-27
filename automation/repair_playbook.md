# EpiScope 360 — Autonomous Repair Playbook

## Self-Correction Protocol
1. Detect error from XML validator, pytest, Hyper API, or Tableau Desktop diagnostic log.
2. Capture logs + screenshot (when GUI open).
3. Search `automation/repair_memory.json` for known root-cause pattern.
4. Create recovery checkpoint in `backups/`.
5. Apply minimal targeted fix (never blind full XML rewrite).
6. Run structural + analytical + regression tests.
7. Open in actual Tableau Desktop 2026.2, inspect logs & rendering, save & reopen.
8. Record outcome in `automation/repair_memory.json` and `automation/error_history.jsonl`.

## Tableau XML Compatibility Rules
- Preserve `version="18.1"` and native manifest ordering from Tableau reference workbook.
- Never insert `<computed-sort>` elements (use `<shelf-sort-v2>` only).
- Ensure unique zone IDs per dashboard and valid worksheet references.
- Always guard division with `IF SUM(...) > 0 THEN ... END`.
- Never kill pre-existing user Tableau processes (check window title before touching).
