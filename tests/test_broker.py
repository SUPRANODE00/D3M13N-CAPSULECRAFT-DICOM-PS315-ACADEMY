import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from dicom_ps315_broker import *  # noqa
from dicom_ps315_broker.core import deidentify_broker, phi_scan, strip_private_tags, temporal_parity_ms

KEY = b"synthetic-lab-key-not-a-real-secret"
CANON = "SYNTHETIC-001"

def fixtures():
    dicom = {"(0010,0010)": "Synthetic^Example", "(0010,0020)": CANON,
             "(0020,000D)": "1.2.840.99999.1.2.3", "(0020,000E)": "1.2.840.99999.1.2.4",
             "(0008,0018)": "1.2.840.99999.1.2.5", "(0008,0020)": "20260115",
             "(0008,002A)": "20260115103000.000", "(0028,0301)": "NO",
             "(0019,1001)": "private-vendor-data", "(0018,0050)": "5"}
    wearable = [{"subject_id": CANON, "timestamp_utc": "2026-01-15T10:30:00.500+00:00", "heart_rate_bpm": 62}]
    ep = {"patient_id": CANON, "recording_start_time": "2026-01-15T10:29:59.250+00:00", "modality": "VEP"}
    return dicom, wearable, ep

class TestBroker(unittest.TestCase):
    def test_pseudo_deterministic_and_keyed(self):
        self.assertEqual(generate_pseudo_id(CANON, KEY), generate_pseudo_id(CANON, KEY))
        self.assertNotEqual(generate_pseudo_id(CANON, KEY), generate_pseudo_id(CANON, b"other-key"))
        self.assertEqual(len(generate_pseudo_id(CANON, KEY)), 16)
    def test_uid_format_and_length(self):
        uid = generate_dicom_uid("1.2.840.99999.1.2.3", KEY)
        self.assertTrue(uid.startswith("2.25.")); self.assertLessEqual(len(uid), 64)
        self.assertEqual(uid, generate_dicom_uid("1.2.840.99999.1.2.3", KEY))
    def test_date_shift_multiple_of_7_and_range(self):
        for i in range(50):
            s = get_subject_date_shift_days(f"SYNTHETIC-{i:03d}", KEY)
            self.assertEqual(s % 7, 0); self.assertGreaterEqual(s, -728); self.assertLessEqual(s, -364)
    def test_private_tag_stripping_and_allowlist(self):
        d, _, _ = fixtures()
        self.assertNotIn("(0019,1001)", strip_private_tags(d))
        self.assertIn("(0019,1001)", strip_private_tags(d, {"(0019,1001)"}))
        self.assertIn("(0018,0050)", strip_private_tags(d))
    def test_temporal_parity_exact_ms(self):
        r = temporal_parity_ms("2026-01-15T10:30:00.500+00:00", "2026-01-15T10:29:59.250+00:00",
                               "2025-01-02T10:30:00.500+00:00", "2025-01-02T10:29:59.250+00:00")
        self.assertTrue(r["exact"]); self.assertEqual(r["difference_ms"], 0)
    def test_phi_scan_catches_planted_identifier(self):
        planted = "contact " + "MRN-" + "1234567" + " for details"  # planted synthetic identifier
        self.assertTrue(phi_scan({"note": planted}))
        self.assertTrue(phi_scan({"note": "someone@example.invalid"}))
        self.assertFalse(phi_scan({"note": "synthetic protocol A"}))
    def test_broker_join_three_modalities(self):
        d, w, ep = fixtures()
        out = deidentify_broker(d, w, ep, CANON, KEY, original_oid_roots=["1.2.840.99999"])
        pseudo = out["pseudo_subject_id"]
        self.assertEqual(out["dicom"]["(0010,0020)"], pseudo)
        self.assertEqual(out["wearable"][0]["subject_id"], pseudo)
        self.assertEqual(out["evoked_potentials"]["patient_id"], pseudo)
        self.assertNotIn("(0010,0010)", out["dicom"]); self.assertNotIn("(0019,1001)", out["dicom"])
        self.assertTrue(out["dicom"]["(0020,000D)"].startswith("2.25."))
        self.assertTrue(out["validation_gates"]["passed"], out["validation_gates"])
        self.assertEqual(out["validation_gates"]["audit"]["(0012,0062) PatientIdentityRemoved"], "YES")
        parity = temporal_parity_ms(w[0]["timestamp_utc"], ep["recording_start_time"],
                                    out["wearable"][0]["timestamp_utc"], out["evoked_potentials"]["recording_start_time"])
        self.assertTrue(parity["exact"])
    def test_burned_in_flag(self):
        self.assertTrue(check_burned_in_annotation({})["requires_pixel_redaction_review"])
        self.assertTrue(check_burned_in_annotation({"(0028,0301)": "YES"})["requires_pixel_redaction_review"])
        self.assertFalse(check_burned_in_annotation({"(0028,0301)": "NO"})["requires_pixel_redaction_review"])
    def test_examples_are_synthetic_and_joinable(self):
        root = pathlib.Path(__file__).resolve().parents[1] / "examples"
        w = json.loads((root / "synthetic-wearable.json").read_text())
        ep = json.loads((root / "synthetic-ep-header.json").read_text())
        self.assertIn("SYNTHETIC", json.dumps(w) + json.dumps(ep))

if __name__ == "__main__":
    unittest.main()
