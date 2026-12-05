# Correction Note — table2_results.json

**Date:** 2026-12-04 (post-publication audit)
**File:** `table2_results.json` (scan timestamp 2026-03-09T03:38:48Z)

The stored results file labels one entry with the display name
**"Gemini-2.5-pro"**, but the model actually scanned — recorded in the same
entry's `model` field — is **`google/gemini-2.0-flash-001`** (Gemini 2.0
Flash), consistent with the README results table.

The display name in the JSON is wrong; the underlying scan data is
unaffected. The stored artifact has deliberately **not** been rewritten, so
the original research record remains intact — this note is the correction
of record.
