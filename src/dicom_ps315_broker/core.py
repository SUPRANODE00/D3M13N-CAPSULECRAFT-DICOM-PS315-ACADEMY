"""Core lab implementation from Erik Ivan Rivera's DICOM PS3.15 module.

Synthetic-data educational reference only. Secret keys belong in an HSM/KMS
in any real system and must never be committed. No real PHI belongs here.
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import re
from datetime import datetime, timedelta, timezone

EXTERNAL_ACTIONS_ENABLED = False

# Regexes for the zero-PHI gate. Deliberately conservative / synthetic-lab grade;
# a real deployment needs human privacy review and validated tooling.
PHI_PATTERNS = {
    "mrn_like": re.compile(r"\bMRN[-_ ]?\d{4,}\b", re.I),
    "ssn_like": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
    "phone": re.compile(r"\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
    "person_name_field": re.compile(r"\bPatientName\s*[:=]\s*\S+", re.I),
}


def generate_pseudo_id(canonical_id: str, secret_key: bytes) -> str:
    """HMAC-SHA256 pseudonym (first 16 hex chars), per the module lab."""
    if not canonical_id:
        raise ValueError("canonical_id must be non-empty")
    if not secret_key:
        raise ValueError("secret_key must be non-empty (supply from HSM/KMS)")
    return hmac.new(secret_key, canonical_id.encode("utf-8"), hashlib.sha256).hexdigest()[:16]


def generate_dicom_uid(original_uid: str, secret_key: bytes) -> str:
    """Deterministic UID remap under the 2.25 UUID arc; validates <=64 chars."""
    if not original_uid or not secret_key:
        raise ValueError("original_uid and secret_key are required")
    digest = hmac.new(secret_key, original_uid.encode("utf-8"), hashlib.sha256).digest()
    uid_int = int.from_bytes(digest[:16], byteorder="big")
    uid = f"2.25.{uid_int}"
    if len(uid) > 64:  # DICOM UID limit
        raise ValueError(f"generated UID exceeds 64 chars: {len(uid)}")
    return uid


def get_subject_date_shift_days(canonical_id: str, secret_key: bytes) -> int:
    """Deterministic per-subject shift: multiple of 7, in [-728, -364] days.

    weeks = (digest % 52) + 52  -> 52..103 weeks -> -364..-721 days.
    (Module text describes the -365..-730 design envelope; the formula's
    exact reachable range is -364..-721, always a multiple of 7.)
    """
    if not canonical_id or not secret_key:
        raise ValueError("canonical_id and secret_key are required")
    digest = hmac.new(
        secret_key, b"DATE_SHIFT_" + canonical_id.encode("utf-8"), hashlib.sha256
    ).digest()
    weeks = (int.from_bytes(digest[:4], byteorder="big") % 52) + 52
    return -1 * (weeks * 7)


def _parse_tag(tag: str) -> tuple[int, int] | None:
    m = re.fullmatch(r"\(?([0-9A-Fa-f]{4})[, ]([0-9A-Fa-f]{4})\)?", str(tag).strip())
    return (int(m.group(1), 16), int(m.group(2), 16)) if m else None


def strip_private_tags(dataset: dict, allowlist: set[str] | None = None) -> dict:
    """Remove odd-group (private) tags unless allowlisted. Returns a copy."""
    allow = {t.upper().replace(" ", "") for t in (allowlist or set())}
    out = {}
    for tag, value in dataset.items():
        parsed = _parse_tag(tag)
        normalized = str(tag).upper().replace(" ", "")
        if parsed and parsed[0] % 2 == 1 and normalized not in allow:
            continue
        out[tag] = copy.deepcopy(value)
    return out


def check_burned_in_annotation(dataset: dict) -> dict:
    """(0028,0301) Burned In Annotation gate."""
    value = dataset.get("(0028,0301)", dataset.get("0028,0301"))
    needs = value is None or str(value).strip().upper() == "YES"
    return {
        "tag": "(0028,0301)",
        "value": value,
        "requires_pixel_redaction_review": needs,
        "reason": "YES or absent: route through OCR/pixel-redaction review before transmission"
        if needs else "NO: no burned-in annotation declared (still human-review)",
    }


def _shift_iso(value: str, days: int) -> str:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return (dt + timedelta(days=days)).isoformat()


def _shift_dicom_dt(value: str, days: int) -> str:
    # Accept YYYYMMDD, YYYYMMDDHHMMSS[.ffffff], or ISO strings.
    v = str(value)
    for fmt in ("%Y%m%d%H%M%S.%f", "%Y%m%d%H%M%S", "%Y%m%d"):
        try:
            return (datetime.strptime(v, fmt) + timedelta(days=days)).strftime(fmt)
        except ValueError:
            continue
    return _shift_iso(v, days)


def temporal_parity_ms(original_a: str, original_b: str, shifted_a: str, shifted_b: str) -> dict:
    """Assert (shifted_a - shifted_b) == (original_a - original_b) to the ms."""
    def parse(s: str) -> datetime:
        try:
            return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        except ValueError:
            for fmt in ("%Y%m%d%H%M%S.%f", "%Y%m%d%H%M%S", "%Y%m%d"):
                try:
                    return datetime.strptime(str(s), fmt)
                except ValueError:
                    continue
            raise
    orig_ms = (parse(original_a) - parse(original_b)).total_seconds() * 1000
    shift_ms = (parse(shifted_a) - parse(shifted_b)).total_seconds() * 1000
    return {"original_delta_ms": orig_ms, "shifted_delta_ms": shift_ms,
            "difference_ms": shift_ms - orig_ms, "exact": shift_ms == orig_ms}


def uid_entanglement_check(uids: list[str], original_oid_roots: list[str]) -> dict:
    hits = [u for u in uids for r in original_oid_roots if u.startswith(r)]
    return {"passed": not hits, "entangled_uids": hits,
            "checked_roots": list(original_oid_roots)}


def phi_scan(obj, _path: str = "$") -> list[dict]:
    """Zero-PHI regex scan over all string fields/keys. Returns findings."""
    findings = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            findings += phi_scan(str(k), f"{_path}.<key>")
            findings += phi_scan(v, f"{_path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            findings += phi_scan(v, f"{_path}[{i}]")
    elif isinstance(obj, str):
        for name, pat in PHI_PATTERNS.items():
            if pat.search(obj):
                findings.append({"path": _path, "pattern": name})
    return findings


def audit_record(pseudo_subject_id: str, method: str = "DICOM PS3.15 Basic Profile + Retain Longitudinal Temporal Information Modified Dates (synthetic lab)") -> dict:
    return {
        "(0012,0062) PatientIdentityRemoved": "YES",
        "(0012,0063) DeidentificationMethod": method,
        "transaction_subject": pseudo_subject_id,  # pseudonym, never raw MRN
        "external_actions_enabled": EXTERNAL_ACTIONS_ENABLED,
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
    }


def deidentify_broker(dicom: dict, wearable: list[dict], ep_header: dict,
                      canonical_id: str, secret_key: bytes,
                      private_tag_allowlist: set[str] | None = None,
                      original_oid_roots: list[str] | None = None) -> dict:
    """Synthetic cross-modal broker: join 3 modalities on Pseudo_Subject_ID.

    Inputs are synthetic dicts only. Applies identical date shift to imaging,
    wearable timestamps, and EP start; remaps UIDs; strips private tags.
    """
    pseudo = generate_pseudo_id(canonical_id, secret_key)
    shift = get_subject_date_shift_days(canonical_id, secret_key)

    d = strip_private_tags(dicom, private_tag_allowlist)
    burned = check_burned_in_annotation(dicom)
    uid_map = {}
    for tag in ("(0020,000D)", "(0020,000E)", "(0008,0018)"):  # Study/Series/SOP UID
        if tag in d:
            uid_map[tag] = generate_dicom_uid(str(d[tag]), secret_key)
            d[tag] = uid_map[tag]
    d["(0010,0020)"] = pseudo  # PatientID -> Pseudo_Subject_ID
    d.pop("(0010,0010)", None)  # PatientName removed (Basic Profile X)
    for tag in ("(0008,0020)", "(0008,0021)", "(0008,0022)", "(0008,0023)", "(0008,002A)"):
        if tag in d:
            d[tag] = _shift_dicom_dt(str(d[tag]), shift)
    d["(0012,0062)"] = "YES"
    d["(0012,0063)"] = "PS3.15 Basic + Modified Dates (synthetic lab)"

    wearable_out = []
    for rec in wearable:
        r = dict(rec)
        r["subject_id"] = pseudo
        if "timestamp_utc" in r:
            r["timestamp_utc"] = _shift_iso(str(r["timestamp_utc"]), shift)
        wearable_out.append(r)

    ep = dict(ep_header)
    ep["patient_id"] = pseudo
    if "recording_start_time" in ep:
        ep["recording_start_time"] = _shift_iso(str(ep["recording_start_time"]), shift)

    joined = {"pseudo_subject_id": pseudo, "date_shift_days": shift,
              "dicom": d, "wearable": wearable_out, "evoked_potentials": ep}
    gates = {
        "uid_entanglement": uid_entanglement_check(
            list(uid_map.values()), original_oid_roots or []),
        "burned_in_annotation": burned,
        "phi_findings": phi_scan(joined),
        "audit": audit_record(pseudo),
    }
    gates["passed"] = gates["uid_entanglement"]["passed"] and not gates["phi_findings"]
    joined["validation_gates"] = gates
    return joined
