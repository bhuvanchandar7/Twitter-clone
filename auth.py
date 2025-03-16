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
        name = input("Full Name: ")
        email = input("Email: ")
        while '@' not in email or '.' not in email:
            print("Invalid email. Please include '@' and '.'.")
            email = input("Email: ")
        phone = input("Phone Number (optional): ")
        
        # Password input with confirmation
        while True:
            password = getpass.getpass("Choose a password: ")
            confirm_password = getpass.getpass("Confirm password: ")
            
            if password == confirm_password:
                break
            else:
                print("\nPasswords do not match. Please try again.")

        try:
            # Generate a new user ID
            max_user_id = self.db.fetch_one('SELECT MAX(usr) FROM users;')[0]
            user_id = 1 if max_user_id is None else max_user_id + 1

            # Insert user
            self.db.execute_query('''
            INSERT INTO users (usr, name, email, phone, pwd)
            VALUES (?, ?, ?, ?, ?)
            ''', (user_id, name, email, phone, password))
            
            print("\nSignup successful!")
            print(f"Your User ID is: {user_id}")  # Display the user ID
            input("Press Enter to continue...")
        except sqlite3.IntegrityError:
            print("\nEmail already exists.")
            input("Press Enter to try again...")