# Validation & Leakage Detection Gates

By Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT. Educational, synthetic-data
only; not a HIPAA/GDPR compliance certification. Human privacy review is
required before any real deployment.

No payload may cross to an external node unless it passes every gate. The
reference implementation is `src/dicom_ps315_broker/core.py`; the portal
(`index.html`) mirrors the checklist interactively with synthetic demos.

## Gate 1 — UID entanglement check
Verify StudyInstanceUID (0020,000D), SeriesInstanceUID (0020,000E), and
SOPInstanceUID (0008,0018) no longer contain original organizational OID
roots. Remapped UIDs use the `2.25.<integer>` arc and must be ≤ 64 chars.
`uid_entanglement_check(uids, original_oid_roots)`.

## Gate 2 — Temporal parity test
Assert Shifted_DICOM_AcquisitionTime − Shifted_EP_StartTime ==
Original_DICOM_AcquisitionTime − Original_EP_StartTime, exact to the
millisecond (Δ = 0 ms). The identical per-subject shift (multiple of 7 days)
must be applied to imaging, wearable, and evoked-potential timestamps.
`temporal_parity_ms(...)`.

## Gate 3 — Zero-PHI regex & NER scan
Regex (and, in production, validated NER) across all remaining DICOM string
VRs (LO, SH, PN, LT, ST, UT), JSON keys/values, and EDF+ annotations. The lab
scanner flags MRN-like, SSN-like, email, and phone patterns; a planted
identifier in the test suite proves it fires. `phi_scan(obj)`. A clean lab
scan is necessary, never sufficient, for real data.

## Gate 4 — Private tags & burned-in annotation
Strip odd-group private tags unless allowlisted in a Private Tag Dictionary
(Safe Private Attributes). Check (0028,0301) Burned In Annotation: YES or
absent → OCR/pixel-redaction review before transmission.
`strip_private_tags(...)`, `check_burned_in_annotation(...)`.

## Gate 5 — Audit logging
Log the cryptographic transaction ID (the pseudonym, never the raw MRN) to an
immutable compliance ledger, with (0012,0062) Patient Identity Removed = YES
and (0012,0063) De-identification Method naming the profile + Options used.
`audit_record(pseudo_subject_id)`.

## CI/CD wiring (lab)
Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` on every change;
fail the build on any gate regression. `external_actions_enabled=false`:
gates evaluate locally and transmit nothing.
