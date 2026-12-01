"""models.py - patient, doctor and appointment models with business rules."""

from datetime import datetime, timedelta
from uuid import uuid4


DATE_FORMAT = "%Y-%m-%d %H:%M"


def parse_datetime(value):
    """Convert a user-supplied date/time string into a datetime object."""
    try:
        return datetime.strptime(value.strip(), DATE_FORMAT)
    except (ValueError, AttributeError):
        raise ValueError("Use the date and time format YYYY-MM-DD HH:MM (example: 2026-12-10 09:30).")


def validate_person_name(name, field_label="Name"):
    """Require alphabetic name parts; allow spaces, hyphens and apostrophes."""
    clean_name = str(name).strip()
    parts = clean_name.replace("-", " ").replace("'", " ").replace("’", " ").split()
    if not parts or not all(part.isalpha() for part in parts):
        raise ValueError(f"{field_label} must contain letters only (spaces, hyphens and apostrophes are allowed).")
    return clean_name


class Patient:
    """Store basic information needed to identify a clinic patient."""

    def __init__(self, patient_id, name, phone):
        clean_name = validate_person_name(name, "Patient name")
        clean_phone = str(phone).strip().replace(" ", "").replace("-", "")
        if not clean_phone.isdigit() or not 8 <= len(clean_phone) <= 15:
            raise ValueError("Phone number must contain 8 to 15 digits.")
        self.patient_id = str(patient_id)
        self.name = clean_name.title()
        self.phone = clean_phone

    def to_dict(self):
        return {"patient_id": self.patient_id, "name": self.name, "phone": self.phone}

    @classmethod
    def from_dict(cls, data):
        return cls(data["patient_id"], data["name"], data["phone"])


class Doctor:
    """Store a doctor's basic clinic details."""

    def __init__(self, doctor_id, name, specialty):
        clean_name = validate_person_name(name, "Doctor name")
        if not str(specialty).strip():
            raise ValueError("Doctor specialty is required.")
        self.doctor_id = str(doctor_id)
        self.name = clean_name.title()
        self.specialty = str(specialty).strip().title()

    def to_dict(self):
        return {
            "doctor_id": self.doctor_id,
            "name": self.name,
            "specialty": self.specialty,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["doctor_id"], data["name"], data["specialty"])


class Appointment:
    """Represent one appointment and its current status."""

    DURATION_MINUTES = 30
    VALID_STATUSES = {"Scheduled", "Completed", "Cancelled"}

    def __init__(self, appointment_id, patient_id, doctor_id, start_time,
                 reason="General consultation", status="Scheduled"):
        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid appointment status.")
        if not str(reason).strip():
            raise ValueError("Appointment reason is required.")
        self.appointment_id = str(appointment_id)
        self.patient_id = str(patient_id)
        self.doctor_id = str(doctor_id)
        self.start_time = start_time if isinstance(start_time, datetime) else parse_datetime(start_time)
        self.reason = str(reason).strip()
        self.status = status

    @property
    def end_time(self):
        return self.start_time + timedelta(minutes=self.DURATION_MINUTES)

    def overlaps(self, other):
        """Return True when two 30-minute appointments overlap."""
        return self.start_time < other.end_time and other.start_time < self.end_time

    def to_dict(self):
        return {
            "appointment_id": self.appointment_id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "start_time": self.start_time.strftime(DATE_FORMAT),
            "reason": self.reason,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["appointment_id"], data["patient_id"], data["doctor_id"],
            data["start_time"], data.get("reason", "General consultation"),
            data.get("status", "Scheduled")
        )


class Clinic:
    """Coordinate clinic records and enforce appointment business rules."""

    def __init__(self, name="Olivia University Clinic"):
        self.name = name
        self.patients = {}
        self.doctors = {}
        self.appointments = {}

    @staticmethod
    def _new_id(prefix):
        return f"{prefix}-{uuid4().hex[:8].upper()}"

    def add_patient(self, name, phone):
        patient = Patient(self._new_id("PAT"), name, phone)
        if any(p.phone == patient.phone for p in self.patients.values()):
            raise ValueError("A patient with this phone number is already registered.")
        self.patients[patient.patient_id] = patient
        return patient

    def add_doctor(self, name, specialty):
        doctor = Doctor(self._new_id("DOC"), name, specialty)
        if any(d.name.lower() == doctor.name.lower() for d in self.doctors.values()):
            raise ValueError("A doctor with this name is already registered.")
        self.doctors[doctor.doctor_id] = doctor
        return doctor

    def find_patient(self, patient_id):
        try:
            return self.patients[str(patient_id).strip().upper()]
        except KeyError:
            raise ValueError("Patient was not found.")

    def find_doctor(self, doctor_id):
        try:
            return self.doctors[str(doctor_id).strip().upper()]
        except KeyError:
            raise ValueError("Doctor was not found.")

    def book_appointment(self, patient_id, doctor_id, start_time, reason):
        patient = self.find_patient(patient_id)
        doctor = self.find_doctor(doctor_id)
        start = start_time if isinstance(start_time, datetime) else parse_datetime(start_time)
        candidate = Appointment(self._new_id("APT"), patient.patient_id,
                                 doctor.doctor_id, start, reason)

        for existing in self.appointments.values():
            if existing.status == "Cancelled":
                continue
            if candidate.overlaps(existing) and (
                candidate.doctor_id == existing.doctor_id
                or candidate.patient_id == existing.patient_id
            ):
                raise ValueError(
                    "Booking conflict: this doctor or patient already has an appointment at that time."
                )

        self.appointments[candidate.appointment_id] = candidate
        return candidate

    def cancel_appointment(self, appointment_id):
        appointment = self._find_appointment(appointment_id)
        if appointment.status == "Cancelled":
            raise ValueError("This appointment is already cancelled.")
        if appointment.status == "Completed":
            raise ValueError("A completed appointment cannot be cancelled.")
        appointment.status = "Cancelled"
        return appointment

    def complete_appointment(self, appointment_id):
        appointment = self._find_appointment(appointment_id)
        if appointment.status != "Scheduled":
            raise ValueError("Only scheduled appointments can be marked completed.")
        appointment.status = "Completed"
        return appointment

    def _find_appointment(self, appointment_id):
        try:
            return self.appointments[str(appointment_id).strip().upper()]
        except KeyError:
            raise ValueError("Appointment was not found.")

    def reschedule_appointment(self, appointment_id, new_start_time):
        appointment = self._find_appointment(appointment_id)
        if appointment.status != "Scheduled":
            raise ValueError("Only scheduled appointments can be rescheduled.")
        new_start = new_start_time if isinstance(new_start_time, datetime) else parse_datetime(new_start_time)
        candidate = Appointment(
            appointment.appointment_id, appointment.patient_id,
            appointment.doctor_id, new_start, appointment.reason
        )
        for existing in self.appointments.values():
            if existing.appointment_id == appointment.appointment_id or existing.status == "Cancelled":
                continue
            if candidate.overlaps(existing) and (
                candidate.doctor_id == existing.doctor_id
                or candidate.patient_id == existing.patient_id
            ):
                raise ValueError("New time conflicts with another appointment.")
        appointment.start_time = new_start
        return appointment

    def to_dict(self):
        return {
            "name": self.name,
            "patients": [p.to_dict() for p in self.patients.values()],
            "doctors": [d.to_dict() for d in self.doctors.values()],
            "appointments": [a.to_dict() for a in self.appointments.values()],
        }

    @classmethod
    def from_dict(cls, data):
        clinic = cls(data.get("name", "Olivia University Clinic"))
        for item in data.get("patients", []):
            patient = Patient.from_dict(item)
            clinic.patients[patient.patient_id] = patient
        for item in data.get("doctors", []):
            doctor = Doctor.from_dict(item)
            clinic.doctors[doctor.doctor_id] = doctor
        for item in data.get("appointments", []):
            appointment = Appointment.from_dict(item)
            if appointment.patient_id not in clinic.patients:
                raise ValueError("Saved appointment refers to a missing patient.")
            if appointment.doctor_id not in clinic.doctors:
                raise ValueError("Saved appointment refers to a missing doctor.")
            clinic.appointments[appointment.appointment_id] = appointment
        return clinic
