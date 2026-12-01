# Clinic Appointment Manager

**Course:**  Python Programming  
**Institution:** Olivia University  
**Project:** Module 12.9 – Clinic Appointment Manager  
**Language:** Python 3

## 1. Project description

The Clinic Appointment Manager is a menu-driven Python application designed for a small clinic in Bujumbura. It helps an administrator register patients and doctors, schedule appointments, prevent conflicting bookings, update appointment status, and view clinic reports.

The application uses separate Python modules, JSON persistence, password hashing, input validation, exception handling, audit logging, and automatic unit tests.

## 2. Main features

- Register and list patients.
- Register and list doctors and their specialties.
- Book appointments using date and time.
- Prevent overlapping bookings for the same doctor or patient.
- Reschedule, cancel, and complete appointments.
- View all appointments or appointments on a selected date.
- Display a clinic summary report.
- Save and reload records using JSON.
- Administrator authentication with a salted PBKDF2-HMAC-SHA256 password hash.
- Record important events in a timestamped audit log.
- Run automatic tests for important business rules.

## 3. Project files

| File | Responsibility |
|---|---|
| `models.py` | Patient, Doctor, Appointment and Clinic classes; validation and business rules |
| `storage.py` | Save and load clinic records in JSON |
| `security.py` | Administrator password hashing, checking and audit logging |
| `setup_admin.py` | Securely create the administrator password |
| `main.py` | Menu, input, user interaction and error handling |
| `tests.py` | Automatic tests of the application rules |

Runtime files are created automatically:
- `admin.json` – salted password hash and salt; never stores the plain password.
- `clinic_data.json` – patient, doctor and appointment records.
- `audit.log` – timestamped security and activity events.

## 4. Requirements

- Python 3.10 or later.
- No third-party packages are required.

## 5. Installation and running

Step 1: Download the project
1. Open the GitHub repository: https://github.com/QueenTech1/Clinic_Appointment_Manager
2. Click the green Code button.
3. Select Download ZIP.
4. Extract the downloaded ZIP file.

Step 2: Open the project
1. Extract the project folder.
2. Open the folder in Visual Studio Code.
3. Open the VS Code terminal in the project folder.
4. Create the administrator password:

   ```bash
   python setup_admin.py
   ```

5. Start the application:

   ```bash
   python main.py
   ```

6. Enter the administrator password when prompted.

On Windows, `py` can be used instead of `python` if that is the command configured on the computer.

## 6. Date and time format

Enter appointment date and time in this format:

`YYYY-MM-DD HH:MM`

Example: `2026-12-10 09:30`

Each appointment occupies a 30-minute time slot. The system rejects overlapping appointments for the same doctor and overlapping appointments for the same patient. A cancelled appointment no longer blocks its time slot.

## 7. Business rules

1. Patient name and phone number are required. Patient names must use letters only; spaces, hyphens and apostrophes are allowed. Names containing digits or other symbols are rejected, and the program asks again.
2. A patient phone number must contain 8 to 15 digits.
3. A patient phone number can belong to only one registered patient.
4. Doctor name and specialty are required.
5. Duplicate doctor names are rejected.
6. An appointment must refer to an existing patient and doctor.
7. Appointment reason is required.
8. Appointments last 30 minutes.
9. A doctor cannot have overlapping active appointments.
10. A patient cannot have overlapping active appointments.
11. Cancelled appointments do not block a time slot.
12. Only scheduled appointments can be completed or rescheduled.
13. Completed appointments cannot be cancelled.
14. Administrator passwords must contain at least 10 characters and at least one digit.
15. After three failed login attempts, access is blocked for that program run.

## 8. Testing

Run the automatic tests from the terminal:

```bash
python -m unittest -v
```

The tests cover patient validation, duplicate records, appointment booking, doctor and patient double-booking, cancellation, rescheduling, JSON persistence, and password security.

## 9. Example demonstration

1. Run `setup_admin.py` and create an administrator password.
2. Run `main.py` and log in.
3. Register a patient.
4. Register a doctor.
5. Book an appointment for the patient with that doctor.
6. Try booking another appointment for the same doctor at an overlapping time. The system should reject it.
7. View appointments and the clinic summary report.
8. Cancel an appointment and book another appointment in the released time slot.
9. Exit, restart the application, and show that the saved records remain available.

## 10. Security and responsible use

- Passwords are hashed with a random salt; plain passwords are not written to the password file.
- Password input is hidden using Python's `getpass` module.
- Failed logins and important actions are recorded in `audit.log`.
- Invalid operations are rejected with clear messages.
- The program fails closed if administrator credentials are missing or invalid.
- Do not commit `admin.json`, `clinic_data.json`, or `audit.log` to a public GitHub repository.
- This is an educational project, not a certified clinical records system. Do not enter real patient medical or other sensitive information.

## 11. Author

Students name: MWAMIKAZI Antoinette & HAKIZIMANA Sheilla  
Registration number: OUB/BSEN/2024/0031 & OUB/BSEN/2024/0028  
Course: Python Programming  
Institution: Olivia University  
Date: 1st/December/2026
