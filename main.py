"""main.py - command-line interface for the Clinic Appointment Manager."""

import getpass
from datetime import datetime
import security
import storage
from models import parse_datetime, validate_person_name


MAX_LOGIN_ATTEMPTS = 3


def login():
    """Allow access only after successful administrator authentication."""
    for attempt in range(1, MAX_LOGIN_ATTEMPTS + 1):
        password = getpass.getpass("Administrator password: ")
        if security.check_password(password):
            security.log_event("administrator login successful")
            print("\nLogin successful. Welcome.")
            return True
        print("Access denied.")
        security.log_event("administrator login failed", level="WARNING")
    print("Access blocked for this run after three failed attempts.")
    security.log_event("login blocked after three failures", level="WARNING")
    return False


def ask_non_empty(prompt):
    value = input(prompt).strip()
    if not value:
        raise ValueError("This field is required.")
    return value


def ask_patient_name():
    """Keep asking until the user enters a valid alphabetic patient name."""
    while True:
        value = input("Patient full name: ").strip()
        try:
            return validate_person_name(value, "Patient name")
        except ValueError as error:
            print("Invalid name:", error)
            print("Please enter the patient's name using letters only.")


def ask_datetime(prompt="Appointment date and time (YYYY-MM-DD HH:MM): "):
    return parse_datetime(input(prompt))


def print_patients(clinic):
    print("\nPATIENTS")
    print("-" * 68)
    print(f"{'ID':<15}{'NAME':<30}{'PHONE':<18}")
    for patient in sorted(clinic.patients.values(), key=lambda item: item.name):
        print(f"{patient.patient_id:<15}{patient.name:<30}{patient.phone:<18}")
    if not clinic.patients:
        print("No patients registered.")


def print_doctors(clinic):
    print("\nDOCTORS")
    print("-" * 68)
    print(f"{'ID':<15}{'NAME':<28}{'SPECIALTY':<22}")
    for doctor in sorted(clinic.doctors.values(), key=lambda item: item.name):
        print(f"{doctor.doctor_id:<15}{doctor.name:<28}{doctor.specialty:<22}")
    if not clinic.doctors:
        print("No doctors registered.")


def print_appointments(clinic, appointments=None):
    items = list(appointments if appointments is not None else clinic.appointments.values())
    items.sort(key=lambda item: item.start_time)
    print("\nAPPOINTMENTS")
    print("-" * 110)
    print(f"{'ID':<14}{'DATE & TIME':<19}{'PATIENT':<22}{'DOCTOR':<22}{'STATUS':<13}{'REASON'}")
    for appointment in items:
        patient = clinic.patients.get(appointment.patient_id)
        doctor = clinic.doctors.get(appointment.doctor_id)
        patient_name = patient.name if patient else "Unknown"
        doctor_name = doctor.name if doctor else "Unknown"
        date_text = appointment.start_time.strftime("%Y-%m-%d %H:%M")
        print(f"{appointment.appointment_id:<14}{date_text:<19}{patient_name:<22}"
              f"{doctor_name:<22}{appointment.status:<13}{appointment.reason}")
    if not items:
        print("No appointments found.")


def show_report(clinic):
    total = len(clinic.appointments)
    scheduled = sum(a.status == "Scheduled" for a in clinic.appointments.values())
    completed = sum(a.status == "Completed" for a in clinic.appointments.values())
    cancelled = sum(a.status == "Cancelled" for a in clinic.appointments.values())
    print("\n========== CLINIC SUMMARY REPORT ==========")
    print("Clinic:", clinic.name)
    print("Registered patients:", len(clinic.patients))
    print("Registered doctors:", len(clinic.doctors))
    print("Total appointments:", total)
    print("Scheduled:", scheduled)
    print("Completed:", completed)
    print("Cancelled:", cancelled)
    print("===========================================")


def menu():
    print("""
========== CLINIC APPOINTMENT MANAGER ==========
1. Register patient
2. Register doctor
3. View all patients
4. View all doctors
5. Book appointment
6. View all appointments
7. View appointments for a date
8. Reschedule appointment
9. Cancel appointment
10. Mark appointment as completed
11. Clinic summary report
0. Save and exit
================================================
""")


def run_menu(clinic):
    while True:
        menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            storage.save(clinic)
            security.log_event("administrator exited; clinic data saved")
            print("Clinic data saved. Goodbye.")
            return

        try:
            if choice == "1":
                patient = clinic.add_patient(
                    ask_patient_name(),
                    ask_non_empty("Patient phone number: ")
                )
                print(f"Patient registered. Patient ID: {patient.patient_id}")
                security.log_event(f"patient registered: {patient.patient_id}")

            elif choice == "2":
                doctor = clinic.add_doctor(
                    ask_non_empty("Doctor full name: "),
                    ask_non_empty("Doctor specialty: ")
                )
                print(f"Doctor registered. Doctor ID: {doctor.doctor_id}")
                security.log_event(f"doctor registered: {doctor.doctor_id}")

            elif choice == "3":
                print_patients(clinic)

            elif choice == "4":
                print_doctors(clinic)

            elif choice == "5":
                if not clinic.patients or not clinic.doctors:
                    raise ValueError("Register at least one patient and one doctor first.")
                print_patients(clinic)
                patient_id = ask_non_empty("Enter patient ID: ").upper()
                print_doctors(clinic)
                doctor_id = ask_non_empty("Enter doctor ID: ").upper()
                start = ask_datetime()
                reason = ask_non_empty("Appointment reason: ")
                appointment = clinic.book_appointment(patient_id, doctor_id, start, reason)
                print("Appointment booked. Appointment ID:", appointment.appointment_id)
                security.log_event(f"appointment booked: {appointment.appointment_id}")

            elif choice == "6":
                print_appointments(clinic)

            elif choice == "7":
                selected_date = input("Enter date (YYYY-MM-DD): ").strip()
                try:
                    datetime.strptime(selected_date, "%Y-%m-%d")
                except ValueError:
                    raise ValueError("Enter the date in YYYY-MM-DD format.")
                day_items = [
                    a for a in clinic.appointments.values()
                    if a.start_time.strftime("%Y-%m-%d") == selected_date
                ]
                print_appointments(clinic, day_items)

            elif choice == "8":
                appointment_id = ask_non_empty("Appointment ID: ").upper()
                new_time = ask_datetime("New date and time (YYYY-MM-DD HH:MM): ")
                clinic.reschedule_appointment(appointment_id, new_time)
                print("Appointment rescheduled.")
                security.log_event(f"appointment rescheduled: {appointment_id}")

            elif choice == "9":
                appointment_id = ask_non_empty("Appointment ID to cancel: ").upper()
                clinic.cancel_appointment(appointment_id)
                print("Appointment cancelled.")
                security.log_event(f"appointment cancelled: {appointment_id}")

            elif choice == "10":
                appointment_id = ask_non_empty("Appointment ID to complete: ").upper()
                clinic.complete_appointment(appointment_id)
                print("Appointment marked as completed.")
                security.log_event(f"appointment completed: {appointment_id}")

            elif choice == "11":
                show_report(clinic)

            else:
                print("Unknown option. Please choose a number from the menu.")
                continue

            # Save after every successful operation so a sudden exit loses less data.
            storage.save(clinic)

        except ValueError as error:
            print("Error:", error)
            security.log_event(f"operation rejected: {error}", level="WARNING")
        except (OSError, TypeError) as error:
            print("A file or data error occurred:", error)
            security.log_event(f"system error: {type(error).__name__}", level="ERROR")


def main():
    print("\n*** CLINIC APPOINTMENT MANAGER ***")
    try:
        if not login():
            return
        clinic = storage.load()
        run_menu(clinic)
    except (OSError, ValueError) as error:
        print("The program could not start safely:", error)
        security.log_event(f"startup failed: {type(error).__name__}", level="ERROR")


if __name__ == "__main__":
    main()
