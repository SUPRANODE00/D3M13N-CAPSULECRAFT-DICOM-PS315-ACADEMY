"""DICOM PS3.15 privacy-preserving multi-modal synchronization broker.

Educational / synthetic-data only. Not medical advice and not a HIPAA/GDPR
compliance certification. external_actions_enabled = False.
"""
from .core import (
    EXTERNAL_ACTIONS_ENABLED,
    audit_record,
    check_burned_in_annotation,
    deidentify_broker,
    generate_dicom_uid,
    generate_pseudo_id,
    get_subject_date_shift_days,
    phi_scan,
    strip_private_tags,
    temporal_parity_ms,
    uid_entanglement_check,
)

__version__ = "0.1.0"
__all__ = [
    "EXTERNAL_ACTIONS_ENABLED", "__version__", "audit_record",
    "check_burned_in_annotation", "deidentify_broker", "generate_dicom_uid",
    "generate_pseudo_id", "get_subject_date_shift_days", "phi_scan",
    "strip_private_tags", "temporal_parity_ms", "uid_entanglement_check",
]
