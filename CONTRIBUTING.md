# Contributing

By Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT. Thank you for helping this
training publish, retain sponsors, and keep advancing.

## The synthetic-data-only rule (non-negotiable)
- **No real PHI, ever** — no real patient identifiers, MRNs, names, dates,
  images, device IDs, or annotations in code, fixtures, issues, or PRs.
- Synthetic subjects only (e.g. `SYNTHETIC-001`); invented OID roots only.
- **No secret keys** in the repo or issues. Demo keys are generated in-tab or
  in tests; real keys belong in an HSM/KMS.
- Label simulated material SYNTHETIC / SIMULATED. This project is educational
  only — not medical advice, not a HIPAA/GDPR compliance certification.
- `external_actions_enabled=false`: contributions must not add transmission
  of data to external services.

## How to contribute
1. Open a *Community contribution* issue describing the variant or fix
   (stack, formats, lab/quiz needs).
2. Keep changes small, add/extend tests in `tests/`, and run:
   `PYTHONPATH=src python3 -m unittest discover -s tests -v`
3. Preserve attribution to Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT.
