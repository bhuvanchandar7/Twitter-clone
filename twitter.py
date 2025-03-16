from database import Database
from auth import Auth
from ComposeTweets import TweetCompose
from UserInteraction import UserInteract
from UserManagement import UserManagement
from TweetInteraction import TweetSearch
from FavoriteList import FavoriteLists
import os

class TwitterClone:
    def __init__(self):
        """
        Initialize the Twitter Clone system.
        """
        self.db = Database('twitter.db')
        self.auth = Auth(self.db)
        self.compose_tweet = TweetCompose(self.db)
        self.user_interact = UserInteract(self.db)  # Fixed: Renamed from SearchInteract
        self.user_management = UserManagement(self.db)
        self.tweet_search = TweetSearch(self.db, self.user_interact, self.compose_tweet) 

    def _clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def main_menu(self):
        while True:
            self._clear_screen()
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
        while True:
            self._clear_screen()
            print(f"\n--- Welcome, User {user_id} ---")
            print("1. View Tweets from Followed Users")
            print("2. Search for Tweets")
            print("3. Search for Users")
            print("4. Compose a Tweet")
            print("5. Profile")
            print("6. List Favorite Lists")
            print("7. Logout")
            
            choice = input("\nEnter your choice (1-7): ")
            
            self._clear_screen()
            if choice == '1':
                self.user_interact.view_tweets_from_followed(user_id)  # ✅ Fixed function call
            elif choice == '2':
                self.tweet_search.search_tweets(user_id)  
            elif choice == '3':
                self.user_interact.search_users(user_id)  # ✅ Fixed function call
            elif choice == '4':
                self.compose_tweet.post_tweet(user_id)
                input("Press Enter to Continue")
            elif choice == '5':
                self.profile_menu(user_id)
            elif choice == '6':
                self.user_management.list_favorite_lists(user_id)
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
            self._clear_screen()
            print("\n--- Profile ---")
            print("1. Your Profile")
            print("2. Your Followers")
            print("3. Go Back")
            
            choice = input("Enter your choice (1-3): ")
            
            if choice == '1':
                self.view_profile(user_id)
            elif choice == '2':
                self.user_management.list_followers(user_id)
            elif choice == '3':
                break
            else:
                print("Invalid choice. Please try again.")

    def view_profile(self, user_id):
        """
        Display the logged-in user's profile.
        """
        self._clear_screen()
        user = self.db.fetch_one('SELECT name, email, phone FROM users WHERE usr = ?', (user_id,))
        print("\n--- Your Profile ---")
        print(f"Name: {user[0]}")
        print(f"Email: {user[1]}")
        print(f"Phone: {user[2] or 'Not provided'}")
        input("\nPress Enter to continue...")

    def close(self):
        self.db.close()

if __name__ == "__main__":
    app = None  

    try:
        app = TwitterClone()
        app.main_menu()
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if app:  
            app.close()