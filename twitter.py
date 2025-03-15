from database import Database
from auth import Auth
import os
import sys

class TwitterClone:
    def __init__(self, db_name):
        """
        Initialize the Twitter Clone system.
        """
        self.db = Database(db_name)
        self.auth = Auth(self.db)

    def _clear_screen(self):
        """
        Clear the terminal screen.
        """
        os.system('cls' if os.name == 'nt' else 'clear')

    def main_menu(self):
        """
        Display the main menu.
        """
        while True:
            self._clear_screen()  # Clear the screen before displaying the main menu
            print("\n--- Twitter Clone System ---")
            print("1. Login")
            print("2. Sign Up")
            print("3. Exit")
            
            choice = input("\nEnter your choice (1-3): ")
            
            if choice == '1':
                user_id = self.auth.login()
                if user_id:
                    self.logged_in_menu(user_id)
            elif choice == '2':
                self.auth.signup()
            elif choice == '3':
                print("Goodbye!")
                break
            else:
                input("Invalid choice. Press Enter to try again...")

    def logged_in_menu(self, user_id):
        """
        Display the logged-in menu.
        """
        while True:
            self._clear_screen()  # Clear the screen before displaying the logged-in menu
            print(f"\n--- Welcome, User {user_id} ---")
            print("1. View Tweets from Followed Users")
            print("2. Search for Tweets")
            print("3. Search for Users")
            print("4. Compose a Tweet")
            print("5. Profile")
            print("6. List Favorite Lists")
            print("7. Logout")
            
            choice = input("\nEnter your choice (1-7): ")
            
            #All these are placeholder func that are yet to be implemented
            
            if choice == '1':
                self.view_tweets_from_followed(user_id)
            elif choice == '2':
                self.search_tweets(user_id)
            elif choice == '3':
                self.search_users(user_id)
            elif choice == '4':
                self.compose_tweet(user_id)
            elif choice == '5':
                self.profile_menu(user_id)
            elif choice == '6':
                self.list_favorite_lists(user_id)
            elif choice == '7':
                print("Logging out...")
                break
            else:
                input("Invalid choice. Press Enter to try again...")

    def profile_menu(self, user_id):
        """
        Display the profile submenu.
        """
        while True:
            self._clear_screen()  # Clear the screen before displaying the profile menu
            print("\n--- Profile ---")
            print("1. Your Profile")
            print("2. Your Followers")
            print("3. Go Back")
            
            choice = input("Enter your choice (1-3): ")
            
            if choice == '1':
                self.view_profile(user_id)
            elif choice == '2':
                self.list_followers(user_id)
            elif choice == '3':
                break
            else:
                print("Invalid choice. Please try again.")

    def view_profile(self, user_id):
        """
        Display the logged-in user's profile.
        """
        self._clear_screen()  # Clear the screen before displaying the profile
        user = self.db.fetch_one('SELECT name, email, phone FROM users WHERE usr = ?', (user_id,))
        print("\n--- Your Profile ---")
        print(f"Name: {user[0]}")
        print(f"Email: {user[1]}")
        print(f"Phone: {user[2] or 'Not provided'}")
        input("\nPress Enter to continue...")


    def close(self):
        """
        Close the database connection.
        """
        self.db.close()

if __name__ == "__main__":
    
    # Check if a database file name is provided as a command-line argument
    if len(sys.argv) != 2:
        print("Usage: python twitter.py <database_file>")
        sys.exit(1)
    
    db_name = sys.argv[1]  # Get the database file name from the command line
    
    try:
        app = TwitterClone(db_name)
        app.main_menu()
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        app.close()