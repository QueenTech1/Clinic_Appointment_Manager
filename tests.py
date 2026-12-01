"""tests.py - automatic tests for clinic models and business rules."""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from models import Clinic, Patient, Doctor, parse_datetime
import storage
import security


class ClinicManagerTests(unittest.TestCase):
    def setUp(self):
        self.clinic = Clinic("Test Clinic")
        self.patient = self.clinic.add_patient("Aline Ndayizeye", "712345678")
        self.doctor = self.clinic.add_doctor("Dr Eric", "General Medicine")

    def test_patient_requires_name_and_valid_phone(self):
        with self.assertRaises(ValueError):
            Patient("PAT-1", "", "712345678")
        with self.assertRaises(ValueError):
            Patient("PAT-2", "Aline", "71ABC")
        with self.assertRaises(ValueError):
            Patient("PAT-3", "Hakizimana Sheilla 76226225", "76226225")
        with self.assertRaises(ValueError):
            Patient("PAT-4", "76226225", "76226225")
        with self.assertRaises(ValueError):
            Patient("PAT-5", "Aline123", "76226225")
        # Hyphenated and apostrophe names are valid.
        Patient("PAT-6", "Jean-Pierre Ndayizeye", "712345679")
        Patient("PAT-7", "D'Arc Niyonzima", "712345680")

    def test_duplicate_patient_phone_is_rejected(self):
        with self.assertRaises(ValueError):
            self.clinic.add_patient("Another Person", "712345678")

    def test_doctor_duplicate_name_is_rejected(self):
        with self.assertRaises(ValueError):
            self.clinic.add_doctor("dr eric", "Dentistry")

    def test_appointment_can_be_booked(self):
        appointment = self.clinic.book_appointment(
            self.patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "Consultation"
        )
        self.assertEqual(appointment.status, "Scheduled")
        self.assertEqual(appointment.start_time, datetime(2026, 12, 10, 9, 0))

    def test_doctor_double_booking_is_rejected(self):
        self.clinic.book_appointment(
            self.patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "Consultation"
        )
        another_patient = self.clinic.add_patient("Jean Nkurunziza", "798765432")
        with self.assertRaises(ValueError):
            self.clinic.book_appointment(
                another_patient.patient_id, self.doctor.doctor_id,
                "2026-12-10 09:15", "Follow-up"
            )

    def test_same_patient_cannot_book_overlapping_appointments(self):
        second_doctor = self.clinic.add_doctor("Dr Grace", "Dentistry")
        self.clinic.book_appointment(
            self.patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "Consultation"
        )
        with self.assertRaises(ValueError):
            self.clinic.book_appointment(
                self.patient.patient_id, second_doctor.doctor_id,
                "2026-12-10 09:20", "Dental check"
            )

    def test_cancelled_appointment_releases_time_slot(self):
        appointment = self.clinic.book_appointment(
            self.patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "Consultation"
        )
        self.clinic.cancel_appointment(appointment.appointment_id)
        another_patient = self.clinic.add_patient("Jean Nkurunziza", "798765432")
        replacement = self.clinic.book_appointment(
            another_patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "Consultation"
        )
        self.assertEqual(replacement.status, "Scheduled")

    def test_reschedule_conflict_is_rejected(self):
        first = self.clinic.book_appointment(
            self.patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "First"
        )
        second_patient = self.clinic.add_patient("Jean Nkurunziza", "798765432")
        self.clinic.book_appointment(
            second_patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 10:00", "Second"
        )
        with self.assertRaises(ValueError):
            self.clinic.reschedule_appointment(first.appointment_id, "2026-12-10 10:15")

    def test_json_save_and_load(self):
        self.clinic.book_appointment(
            self.patient.patient_id, self.doctor.doctor_id,
            "2026-12-10 09:00", "Consultation"
        )
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "clinic.json")
            storage.save(self.clinic, path)
            restored = storage.load(path)
            self.assertEqual(len(restored.patients), 1)
            self.assertEqual(len(restored.doctors), 1)
            self.assertEqual(len(restored.appointments), 1)

    def test_password_policy_and_authentication(self):
        with self.assertRaises(ValueError):
            security.validate_new_password("short1")
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "admin.json")
            security.set_admin_password("ClinicSecure2026", path)
            self.assertTrue(security.check_password("ClinicSecure2026", path))
            self.assertFalse(security.check_password("WrongPassword1", path))


if __name__ == "__main__":
    unittest.main(verbosity=2)
