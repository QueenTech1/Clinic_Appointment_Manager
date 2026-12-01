"""setup_admin.py - create the clinic administrator password once."""

import getpass
import security


def main():
    print("=== Clinic Appointment Manager: Administrator Setup ===")
    print("Choose a password with at least 10 characters and one digit.")
    while True:
        password = getpass.getpass("New administrator password: ")
        confirmation = getpass.getpass("Confirm password: ")
        if password != confirmation:
            print("Passwords do not match. Try again.")
            continue
        try:
            security.set_admin_password(password)
            security.log_event("administrator password created")
            print("Administrator password created successfully.")
            break
        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
