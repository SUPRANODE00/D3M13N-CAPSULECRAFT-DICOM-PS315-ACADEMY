# Developer Training Module: Privacy-Preserving Multi-Modal Data Synchronization

**By Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT**

> Educational, synthetic-data only. Not medical advice; not a HIPAA/GDPR
> compliance certification. No real PHI ever. `external_actions_enabled=false`.
> Human privacy review required before any real deployment. Secret keys only
> in an HSM/KMS, never committed.

**Target Audience:** Data Engineers, Medical Imaging Developers, Backend &
Pipeline Architects
**Prerequisites:** Familiarity with DICOM tag structures, REST/streaming APIs,
and basic cryptography (hashing/HMAC).
**Estimated Duration:** 4 Hours (Lecture + Hands-on Lab)

## Module Overview & Objectives

When integrating clinical imaging (DICOM) with continuous wearable telemetry
(e.g., ECG/PPG) and high-frequency evoked potentials (e.g., EEG/EMG) across
external nodes, standard anonymization breaks cross-modality joins and
relative timestamps.

By the end of this module, developers will be able to:

1. Configure DICOM PS3.15 Basic Application Level Confidentiality Profiles and
   appropriate Options to strip Protected Health Information (PHI) without
   destroying analytical utility.
2. Architect a Deterministic Pseudonymization Engine to maintain relational
   integrity across isolated data silos.
3. Implement Cryptographic Date/Time Shifting to synchronize millisecond-level
   telemetry and evoked potential streams with imaging acquisition times.
4. Build automated Validation & Leakage Detection Gates before data leaves the
   secure perimeter.

---

## Unit 1: Mastering DICOM PS3.15 Confidentiality Profiles

Standard "scrubbing" often fails because naive tag removal breaks DICOM
compliance, while overly conservative scrubbing leaves PHI in private tags or
burned-in pixel data.

### 1.1 The Basic Profile vs. Profile Options

Developers must understand how PS3.15 Annex E dictates tag actions
(X = Remove, Z = Zero/Dummy, D = Replace with non-zero dummy, K = Keep,
C = Clean, U = Replace with UID).

- **The Baseline:** Always start with the Basic Application Level
  Confidentiality Profile.
- **Selecting Options for Multi-Modal Research:** To maintain usability for
  downstream analytics, selectively layer PS3.15 Options:
  - **Retain Longitudinal Temporal Information Modified Dates Option:** Crucial
    for synchronizing imaging with external telemetry. Shifts dates/times
    consistently rather than zeroing them out.
  - **Retain UIDs Option (or Deterministic UID Mapping):** Required if external
    nodes need to reconstruct study/series hierarchies or link to external
    waveform files.
  - **Retain Device Identity Option:** Necessary if wearable telemetry or
    evoked potential hardware calibration depends on knowing the exact
    scanner/sensor model.
  - **Clean Descriptors & Structured Content Options:** Strips embedded
    names/IDs from free-text fields (StudyDescription, SeriesDescription)
    while keeping clinical protocol names intact.

### 1.2 Handling High-Risk Vectors

- **Private Tags:** Default to stripping all odd-numbered group tags
  ((gggg,eeee) where gggg is odd) unless explicitly allowlisted via a Private
  Tag Dictionary (Safe Private Attributes).
- **Burned-In Annotation:** Check (0028,0301) Burned In Annotation. If YES or
  absent on secondary captures/ultrasounds, route the object through an
  OCR/pixel-redaction pipeline before transmission.

---

## Unit 2: Preserving Relational Integrity Across Nodes

To link a DICOM study, a continuous wearable JSON/Parquet stream, and an
evoked potential EDF+ file on an external node without exposing the patient's
MRN, you must use Keyed Deterministic Pseudonymization.

### 2.1 The Cross-Modal Identity Architecture

Never use simple salted hashes (SHA256(MRN + static_salt)), which are
vulnerable to rainbow table attacks if the salt leaks and fail if a patient's
MRN changes.

- **Master Subject Index (MSI):** Maintain an internal, air-gapped lookup table
  mapping internal identifiers (MRN, Wearable_Device_UUID, EP_Session_ID) to a
  single Internal_Canonical_ID.
- **HMAC-SHA256 Pseudonymization:** Generate the external Pseudo_Subject_ID
  using a Hash-based Message Authentication Code (HMAC) with a high-entropy
  secret key stored in a Hardware Security Module (HSM) or KMS:

  `Pseudo_Subject_ID = HMAC-SHA256(Secret_Key, Internal_Canonical_ID)`

- **UID Remapping:** Apply the same HMAC function (formatted into a valid
  ISO/IEC 9834 OID root, e.g., 2.25.<integer>) to StudyInstanceUID,
  SeriesInstanceUID, and SOPInstanceUID so relational trees remain intact
  across external nodes.

### 2.2 Synchronization Schema Across Modalities

Every external node receives data keyed strictly by Pseudo_Subject_ID and
Pseudo_Session_ID:

| Modality | Standard Format | Primary Join Key | Secondary Sync Key |
|---|---|---|---|
| Imaging | DICOM | (0010,0020) PatientID → Pseudo_Subject_ID | (0008,0020) + (0008,0030) (Shifted Acquisition DateTime) |
| Wearable Telemetry | Parquet / Avro / FHIR | subject_id → Pseudo_Subject_ID | timestamp_utc (Shifted by identical subject offset) |
| Evoked Potentials | EDF+ / BIDS / NWB | patient_id → Pseudo_Subject_ID | recording_start_time + high-res sample offset (Δt) |

---

## Unit 3: Temporal Synchronization & Clock Drift Management

Evoked potentials (sampled at 1–10 kHz) and wearables (1–250 Hz) require
sub-second alignment with imaging timestamps.

### 3.1 Subject-Specific Deterministic Date Shifting

- **Per-Subject Offset (ΔD_i):** Derive a consistent integer offset (e.g.,
  between -365 and -730 days) deterministically from the
  Internal_Canonical_ID using your KMS secret.
- **Preserve Time-of-Day & Day-of-Week:** Shift dates by an exact multiple of
  7 days (ΔD_i = 7 × k) if circadian rhythms or weekday/weekend behavioral
  patterns are relevant to the wearable telemetry.
- **Propagate Across All Streams:** Apply the exact same ΔD_i to:
  - All DICOM date/time attributes (StudyDate, SeriesTime,
    AcquisitionDateTime, ContentTime).
  - Every epoch/timestamp in the wearable telemetry stream.
  - The header start timestamp in the evoked potential file.

### 3.2 Handling Hardware Clock Drift

- **Anchor to NTP/PTP:** Ensure internal acquisition gateways sync via Network
  Time Protocol (NTP) or Precision Time Protocol (PTP) before de-identification
  occurs.
- **Relative Offset Encoding:** For evoked potentials triggered during imaging
  (e.g., simultaneous EEG-fMRI), store the trigger events as relative
  microsecond offsets (t_offset_us) from AcquisitionDateTime rather than
  relying on absolute wall-clock strings across separate files.

---

## Unit 4: Hands-On Developer Lab & Validation Gates

### Lab Exercise: Building a Cross-Modal De-Identification Broker

**Scenario:** You are ingesting a brain MRI (DICOM), a 24-hour smartwatch
heart-rate stream (JSON), and a visual evoked potential recording (EDF+) for
synthetic subject **SYNTHETIC-001**. *(Synthetic example subject only — no
real patient or identifier is used anywhere in this module.)*

#### Task 1: Implement the Pseudonymizer (Python)

Reference implementation: `src/dicom_ps315_broker/core.py` in this repository.

```python
import hashlib
import hmac

def generate_pseudo_id(canonical_id: str, secret_key: bytes) -> str:
    return hmac.new(secret_key, canonical_id.encode('utf-8'), hashlib.sha256).hexdigest()[:16]

def generate_dicom_uid(original_uid: str, secret_key: bytes) -> str:
    digest = hmac.new(secret_key, original_uid.encode('utf-8'), hashlib.sha256).digest()
    uid_int = int.from_bytes(digest[:16], byteorder='big')
    return f"2.25.{uid_int}"   # validate: <= 64 chars

def get_subject_date_shift_days(canonical_id: str, secret_key: bytes) -> int:
    digest = hmac.new(secret_key, b"DATE_SHIFT_" + canonical_id.encode('utf-8'), hashlib.sha256).digest()
    weeks = (int.from_bytes(digest[:4], byteorder='big') % 52) + 52
    return -1 * (weeks * 7)    # multiple of 7; reachable range -364..-721 days
```

#### Task 2: Apply DICOM PS3.15 Rules (pydicom)

- Load a sample DICOM dataset.
- Apply Basic Profile + Retain Longitudinal Temporal Information Modified Dates.
- Map PatientID to `generate_pseudo_id()`.
- Shift StudyDate and AcquisitionDateTime using `get_subject_date_shift_days()`.
- Strip all private tags except approved vendor pulse-sequence timing tags.

*(pydicom is an optional extra in this repo — `pip install ".[dicom]"` — the
core broker runs on synthetic tag dictionaries with no hard dependency.)*

#### Task 3: Align Wearable & Evoked Potential Streams

- Parse the corresponding wearable JSON and EDF+ header
  (`examples/synthetic-wearable.json`, `examples/synthetic-ep-header.json`).
- Replace subject identifiers with the identical Pseudo_Subject_ID.
- Shift timestamps by the identical negative week offset.

### Automated CI/CD & Egress Validation Checklist

No payload may cross to an external node unless it passes these automated
checks (detail: [validation-gates.md](validation-gates.md)):

1. **UID Entanglement Check:** Verify StudyInstanceUID and SeriesInstanceUID no
   longer contain original organizational OID roots.
2. **Temporal Parity Test:** Assert that
   Shifted_DICOM_AcquisitionTime − Shifted_EP_StartTime ==
   Original_DICOM_AcquisitionTime − Original_EP_StartTime down to the
   millisecond.
3. **Zero-PHI Regex & NER Scan:** Run Named Entity Recognition (NER) and regex
   checks across all remaining DICOM string VRs (LO, SH, PN, LT, ST, UT), JSON
   keys, and EDF+ annotations.
4. **Audit Logging:** Log the cryptographic transaction ID (not the raw MRN) to
   an immutable compliance ledger ((0012,0062) Patient Identity Removed = YES,
   (0012,0063) De-identification Method).

### Assessment Rubric

- **Pass Criteria (90%+):** Developer successfully routes all three modalities
  through the broker; external node joins imaging, wearable, and evoked
  potential data using only Pseudo_Subject_ID and shifted timestamps; zero PHI
  leakage detected by automated scanner; relative time delta between
  modalities remains exact (±0 ms).

---

## Tailor this module (community)

Want this training adapted to your environment? Open a *Community
contribution* issue and tell us:

- Your team's primary tech stack (e.g., Python/PyDICOM, Java/dcm4che, Apache
  Kafka, AWS HealthLake)
- The specific evoked potential and wearable file formats you use (e.g., EDF+,
  BIDS, NWB, FHIR)
- Whether you need hands-on lab starter code or assessment quiz questions

Exact code templates and exercises can then be generated for your environment.
Synthetic data only — never post real PHI, identifiers, or keys.
