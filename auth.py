import getpass
import sqlite3

class Auth:
    def __init__(self, db):
        """
        Initialize the Auth class with a database connection.
        """
        self.db = db

    def _clear_screen(self):
        """
        Clear the terminal screen.
        """
        import os
        os.system('cls' if os.name == 'nt' else 'clear')

    def login(self):
        """
        Handle user login.
        """
        while True:
            self._clear_screen()  # Clear the screen before displaying the login screen
            print("\n--- Login ---")
            user_id = input("User ID: ")
            password = getpass.getpass("Password: ")

            # Validate login credentials
            user = self.db.fetch_one('SELECT * FROM users WHERE usr = ? AND pwd = ?', (user_id, password))

            if user:
                print("\nLogin successful!")
                input("Press Enter to continue...")
                return user[0]  # Return the user ID
            else:
                print("\nInvalid user ID or password.")
                input("Press Enter to try again...")

    def signup(self):
        """
        Handle user signup.
        """
        self._clear_screen()  # Clear the screen before displaying the signup screen
        print("\n--- Sign Up ---")
        
        name = input("Full Name: ").strip()
        while not name:
            print("Name cannot be empty. Please enter your full name.")
            name = input("Full Name: ").strip()

        # Email validation loop
        while True:
            email = input("Email: ").strip()
            if '@' in email and '.' in email:
                # Check if the email is already in use
                existing_user = self.db.fetch_one('SELECT usr FROM users WHERE email = ?', (email,))
                if existing_user:
                    print("\n⚠️  This email is already registered. Please use a different email or log in.")
                    continue
                break
            else:
                print("Invalid email format. Please include '@' and '.'.")

        phone = input("Phone Number (optional): ").strip()

        # Password input with confirmation
        while True:
            password = getpass.getpass("Choose a password: ")
            confirm_password = getpass.getpass("Confirm password: ")
            
            if password == confirm_password:
                break
            else:
                print("\n⚠️  Passwords do not match. Please try again.")

        try:
            # Generate a new user ID
            max_user_id = self.db.fetch_one('SELECT MAX(usr) FROM users;')[0]
            user_id = 1 if max_user_id is None else max_user_id + 1

            # Insert new user into the database
            self.db.execute_query('''
            INSERT INTO users (usr, name, email, phone, pwd)
            VALUES (?, ?, ?, ?, ?)
            ''', (user_id, name, email, phone, password))

            print("\n✅ Signup successful!")
            print(f"🎉 Your User ID is: {user_id}")  # Display the user ID
            input("Press Enter to continue...")
            
        except sqlite3.IntegrityError:
            print("\n⚠️  An error occurred during signup. Please try again.")
            input("Press Enter to retry...")
