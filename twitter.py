import sqlite3
import os
import getpass

class UserManagementSystem:
    def __init__(self, db_name='/cshome/banisett/CMPUT291/w25-project1-notpetabyte/twitter.db'):
        """
        Initialize the user management system with database connection.
        
        :param db_name: Name of the SQLite database file
        """
        
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _clear_screen(self):
        """
        Clear the terminal screen cross-platform.
        """
        # Works for Windows and Unix-like systems
        os.system('cls' if os.name == 'nt' else 'clear')

    def _create_tables(self):
        """
        Create the necessary tables if they don't exist.
        """
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            usr INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            pwd TEXT NOT NULL
        )
        ''')
        self.conn.commit()

    def _get_next_user_id(self):
        """
        Get the next user ID by finding the largest current user ID and adding 1.
        
        :return: Next user ID
        """
        self.cursor.execute('SELECT MAX(usr) FROM users')
        max_id = self.cursor.fetchone()[0]
        return 1 if max_id is None else max_id + 1

    def login(self):
        """
        Handle user login process.
        """
        while True:
            self._clear_screen()
            print("\n--- Login ---")
            user_id = input("User ID: ")
            password = getpass.getpass("Password: ")

            # Validate login credentials
            self.cursor.execute('SELECT * FROM users WHERE usr = ? AND pwd = ?', (user_id, password))
            user = self.cursor.fetchone()

            if user:
                print("\nLogin successful!")
                input("Press Enter to continue...")
                self.logged_in_menu(user_id)
                break  # Exit the login loop after successful login
            else:
                print("\nInvalid user ID or password.")
                input("Press Enter to try again...")

    def signup(self):
        """
        Handle user signup process.
        """
        self._clear_screen()
        print("\n--- Sign Up ---")
        
        # Collect user information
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
            # Insert user
            user_id = self._get_next_user_id()
            self.cursor.execute('''
            INSERT INTO users (usr, name, email, phone, pwd)
            VALUES (?, ?, ?, ?, ?)
            ''', (user_id, name, email, phone, password))
            
            self.conn.commit()
            print("\nSignup successful! Your user ID is:", user_id)
            input("Press Enter to continue...")
        except sqlite3.IntegrityError:
            print("\nEmail already exists.")
            input("Press Enter to try again...")

    def view_profile(self, user_id):
        """
        Display the logged-in user's profile details.
        
        :param user_id: ID of the logged-in user
        """
        self._clear_screen()
        print("\n--- Your Profile ---")
        
        # Fetch user details
        self.cursor.execute('SELECT * FROM users WHERE usr = ?', (user_id,))
        user = self.cursor.fetchone()
        
        if user:
            print(f"User ID: {user[0]}")
            print(f"Name: {user[1]}")
            print(f"Email: {user[2]}")
            print(f"Phone: {user[3] or 'Not provided'}")
        else:
            print("User not found.")
        
        input("\nPress Enter to continue...")

    def logged_in_menu(self, user_id):
        """
        Menu for logged-in users.
        
        :param user_id: Currently logged-in user ID
        """
        while True:
            self._clear_screen()
            print(f"\n--- Welcome, User {user_id} ---")
            print("1. View Profile")
            print("2. View Tweets")
            print("3. Logout")
            
            choice = input("\nEnter your choice (1-3): ")
            
            if choice == '1':
                self.view_profile(user_id)
            elif choice == '2':
                # Placeholder for viewing tweets (to be implemented)
                print("\nView Tweets feature coming soon!")
                input("Press Enter to continue...")
            elif choice == '3':
                print("\nLogging out...")
                input("Press Enter to continue...")
                return  # Return to the main menu
            else:
                input("Invalid choice. Press Enter to try again...")

    def main_menu(self):
        """
        Main menu of the user management system.
        """
        while True:
            self._clear_screen()
            print("\n--- Twitter Clone System ---")
            print("1. Login")
            print("2. Sign up")
            print("3. Exit")
            
            choice = input("\nEnter your choice (1-3): ")
            
            if choice == '1':
                self.login()
            elif choice == '2':
                self.signup()
            elif choice == '3':
                print("Goodbye!")
                break
            else:
                input("Invalid choice. Press Enter to try again...")

    def close(self):
        """
        Close the database connection.
        """
        self.conn.close()

# Run the application
if __name__ == '__main__':
    try:
        app = UserManagementSystem()
        app.main_menu()
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        app.close()