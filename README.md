# D3M13N 𖤐 CAPSULECRAFT — DICOM PS3.15 Academy

## Privacy-Preserving Multi-Modal Data Synchronization

**Creator / attribution:** Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT

- **Training portal (GitHub Pages):** https://supranode00.github.io/D3M13N-CAPSULECRAFT-DICOM-PS315-ACADEMY/
- **Repository:** https://github.com/SUPRANODE00/D3M13N-CAPSULECRAFT-DICOM-PS315-ACADEMY
- **Full curriculum:** [docs/module.md](docs/module.md) · **Validation gates:** [docs/validation-gates.md](docs/validation-gates.md) · **Sponsors:** [SPONSOR.md](SPONSOR.md)

A comprehensive, four-part developer training module on implementing DICOM
PS3.15 de-identification while preserving multi-modal relational and temporal
integrity across distributed clinical and research pipelines. Standard
anonymization breaks cross-modality joins and relative timestamps; this module
teaches how to keep imaging (DICOM), continuous wearable telemetry (ECG/PPG),
and high-frequency evoked potentials (EEG/EMG) joinable and synchronized —
without exposing identity.

**Target audience:** Data Engineers, Medical Imaging Developers, Backend &
Pipeline Architects.
**Prerequisites:** Familiarity with DICOM tag structures, REST/streaming APIs,
and basic cryptography (hashing/HMAC).
**Estimated duration:** 4 hours (lecture + hands-on lab).

### What you will be able to do

1. Configure DICOM PS3.15 Basic Application Level Confidentiality Profiles and
   appropriate Options to strip Protected Health Information (PHI) without
   destroying analytical utility.
2. Architect a Deterministic Pseudonymization Engine to maintain relational
   integrity across isolated data silos.
3. Implement Cryptographic Date/Time Shifting to synchronize millisecond-level
   telemetry and evoked-potential streams with imaging acquisition times.
4. Build automated Validation & Leakage Detection Gates before data leaves the
   secure perimeter.

### The four units

| Unit | Focus |
|---|---|
| 1 | Mastering DICOM PS3.15 Confidentiality Profiles — action codes (X/Z/D/K/C/U), profile Options, private tags, burned-in annotation |
| 2 | Preserving Relational Integrity Across Nodes — Master Subject Index, HMAC-SHA256 pseudonymization, UID remapping, cross-modal sync schema |
| 3 | Temporal Synchronization & Clock Drift Management — deterministic per-subject date shifting (multiples of 7 days), NTP/PTP anchoring, relative offsets |
| 4 | Hands-On Developer Lab & Validation Gates — cross-modal de-identification broker, CI/CD egress checklist, assessment rubric (90%+ to pass) |

The portal (`index.html`) includes working in-browser **SYNTHETIC** demos
(WebCrypto HMAC-SHA256 pseudo-ID, deterministic `2.25.<int>` UID remapping,
subject date-shift calculator, temporal-parity checker). The Python package
`src/dicom_ps315_broker/` implements the same lab with synthetic fixtures and
a test suite (`tests/`).

## Community

Publish, learn, and advance together — with synthetic data only:

- **Contribute** a lab variant, correction, or format adapter: open an issue
  with the *Community contribution* template (`.github/ISSUE_TEMPLATE/`), then
  see [CONTRIBUTING.md](CONTRIBUTING.md).
- **Tailor this module** for your stack (Python/pydicom, Java/dcm4che, Apache
  Kafka, AWS HealthLake), your evoked-potential/wearable formats (EDF+, BIDS,
  NWB, FHIR), or request lab starter code / assessment quiz questions — open a
  community issue describing the variant.
- **Never** post real PHI, real identifiers, secret keys, or patient data in
  issues, pull requests, or examples. Synthetic fixtures only.

## Sponsors — retain and recognize

Sponsorship keeps this training open and advancing. Recognition (named credit
on the portal and in this repository, attribution on supported materials,
early module review) is offered only with the sponsor's written confirmation;
no endorsement is claimed before that. See [SPONSOR.md](SPONSOR.md) for tracks
and boundaries, and open a *Sponsor / collaboration inquiry* issue to start.
No payment links are published here; Erik Ivan Rivera reviews every inquiry
personally.

## Roadmap — keep advancing

1. **pydicom lab hardening** — real-file synthetic DICOM round-trip with the
   optional `pydicom` extra, private-tag dictionary allowlists.
2. **Kafka / FHIR streaming variant** — pseudonymize and date-shift wearable
   telemetry in-stream with schema-registry gates.
3. **BIDS / NWB variant** — evoked-potential de-identification for BIDS and NWB
   layouts alongside EDF+.
4. **Assessment quiz bank** — auto-graded checks mapped to the 90%+ rubric.
5. **Java/dcm4che and AWS HealthLake tracks** — same broker contract, other stacks.

## Boundaries (read before use)

- **Educational, synthetic-data only.** Every example, fixture, and demo here
  is synthetic/simulated and labelled as such.
- **Not medical advice. Not a HIPAA/GDPR compliance certification.** Passing
  these lab gates does not certify any system or dataset as compliant or
  de-identified under any regulation.
- **No real PHI ever** in this repository, its issues, or its examples.
- `external_actions_enabled=false` — nothing here transmits data anywhere.
- **Human privacy review is required** before any real deployment, with
  qualified privacy/security and legal review for your jurisdiction and data.
- **Secret keys live only in an HSM/KMS** in real systems — never committed,
  never pasted into issues. Demo keys are generated in-tab / in tests only.

## Quick start (lab)

```bash
cd D3M13N-CAPSULECRAFT-DICOM-PS315-ACADEMY
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Optional: `pip install ".[dicom]"` adds pydicom for the file-based lab variant.

## License & citation

MIT — see [LICENSE](LICENSE). Cite via [CITATION.cff](CITATION.cff):
Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT.
