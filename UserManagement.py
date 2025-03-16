from datetime import date
import os

class UserManagement:
    def __init__(self, db):
        """
        Initialize UserManagement with a database instance.
        Handles user profiles, followers, and favorite lists.
        """
        self.db = db

    def _clear_screen(self):
        """
        Clear the terminal screen.
        """
        os.system('cls' if os.name == 'nt' else 'clear')

    #----------------------- USER PROFILE FUNCTIONALITY -----------------------#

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
            self._clear_screen()
            if choice == '1':
                self.view_profile(user_id)
            elif choice == '2':
                self.list_followers(user_id)
            elif choice == '3':
                break
            else:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")
                self._clear_screen()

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
        self._clear_screen()

    #----------------------- FOLLOWERS FUNCTIONALITY -----------------------#
    
    def list_followers(self, user_id):
        """
        List all users who follow the current user.
        Display 5 at a time.
        Allow selecting a follower to see more details.
        """
        self._clear_screen()
        # Get all followers of the current user
        query = '''
        SELECT u.usr, u.name
        FROM users u
        JOIN follows f ON u.usr = f.flwer
        WHERE f.flwee = ?
        ORDER BY u.name
        '''
        followers = self.db.fetch_all(query, (user_id,))
        
        if not followers:
            print("\nYou don't have any followers yet.")
            input("\nPress Enter to continue...")
            self._clear_screen()
            return
        
        offset = 0
        total_followers = len(followers)
        
        while True:
            self._clear_screen()
            print("\n--- Your Followers ---")
            # Display 5 followers at a time
            end_idx = min(offset + 5, total_followers)
            
            for i, (usr, name) in enumerate(followers[offset:end_idx], 1):
                print(f"   {i}. usr: {usr}, name: {name}")
            
            # Check if there are more followers to display
            if end_idx < total_followers:
                show_more = input("\nShow more? (y/n): ").strip().lower()
                if show_more == 'y':
                    offset += 5
                    continue
            
            # Allow selecting a follower
            try:
                choice = int(input("\nSelect a follower to view details (or 0 to go back): "))
                if choice == 0:
                    self._clear_screen()
                    return
                
                if 1 <= choice <= min(5, end_idx - offset):
                    selected_follower_id = followers[offset + choice - 1][0]
                    self.view_follower_details(user_id, selected_follower_id)
                else:
                    print("Invalid choice. Please try again.")
                    input("\nPress Enter to continue...")
                    self._clear_screen()
            except ValueError:
                print("Please enter a number.")
                input("\nPress Enter to continue...")
                self._clear_screen()

    def view_follower_details(self, current_user_id, follower_id):
        """
        View details of a selected follower including:
        - Number of tweets
        - Number of followers
        - Number of following
        - Recent tweets (up to 3)
        - Options to follow or see more tweets
        """
        self._clear_screen()
        # Get follower information
        follower_info = self.db.fetch_one('SELECT usr, name, email FROM users WHERE usr = ?', (follower_id,))
        
        if not follower_info:
            print("\nUser not found.")
            input("\nPress Enter to continue...")
            self._clear_screen()
            return
        
        # Count tweets
        tweet_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM tweets WHERE writer_id = ?', 
            (follower_id,)
        )[0]
        
        # Count followers
        follower_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM follows WHERE flwee = ?', 
            (follower_id,)
        )[0]
        
        # Count following
        following_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM follows WHERE flwer = ?', 
            (follower_id,)
        )[0]
        
        # Get recent tweets (maximum 3)
        recent_tweets = self.db.fetch_all(
            '''
            SELECT tid, tdate, ttime, text
            FROM tweets
            WHERE writer_id = ?
            ORDER BY tdate DESC, ttime DESC
            LIMIT 3
            ''',
            (follower_id,)
        )
        
        # Check if the current user is following this follower
        is_following = self.db.fetch_one(
            'SELECT 1 FROM follows WHERE flwer = ? AND flwee = ?',
            (current_user_id, follower_id)
        )
        
        # Display follower details
        print("\n--- Follower Details ---")
        print(f"User ID: {follower_info[0]}")
        print(f"Name: {follower_info[1]}")
        print(f"Email: {follower_info[2]}")
        print(f"Number of Tweets: {tweet_count}")
        print(f"Number of Followers: {follower_count}")
        print(f"Number of Following: {following_count}")
        
        if recent_tweets:
            print("\n--- Recent Tweets ---")
            for i, (tid, tdate, ttime, text) in enumerate(recent_tweets, 1):
                print(f"   {i}. tid: {tid}, date: {tdate}, time: {ttime}, text: \"{text}\"")
        else:
            print("\nThis user has no tweets.")
        
        while True:
            if not is_following:
                print("\n1. Follow this user")
            else:
                print("\n1. Unfollow this user")
            print("2. See more tweets")
            print("3. Go back")
            
            try:
                choice = int(input("\nEnter your choice (1-3): "))
                
                if choice == 1:
                    if not is_following:
                        self.follow_user(current_user_id, follower_id)
                    else:
                        self.unfollow_user(current_user_id, follower_id)
                    return
                elif choice == 2:
                    self.view_more_tweets(follower_id)
                    return
                elif choice == 3:
                    self._clear_screen()
                    return
                else:
                    print("Invalid choice. Please try again.")
                    input("\nPress Enter to continue...")
                    self._clear_screen()
            except ValueError:
                print("Please enter a number.")
                input("\nPress Enter to continue...")
                self._clear_screen()

    #----------------------- UTILITY FUNCTIONS -----------------------#
    
    def follow_user(self, follower_id, followee_id):
        """
        Follow a user.
        """
        if follower_id == followee_id:
            print("\nYou cannot follow yourself!")
            input("\nPress Enter to continue...")
            return
        
        # Check if already following
        is_following = self.db.fetch_one(
            'SELECT 1 FROM follows WHERE flwer = ? AND flwee = ?',
            (follower_id, followee_id)
        )
        
        if is_following:
            print("\nYou are already following this user.")
            input("\nPress Enter to continue...")
            return
        
        # Follow the user
        try:
            today = date.today().strftime("%Y-%m-%d")
            self.db.execute_query(
                'INSERT INTO follows (flwer, flwee, start_date) VALUES (?, ?, ?)',
                (follower_id, followee_id, today)
            )
            print("\nYou are now following this user.")
            input("\nPress Enter to continue...")
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            input("\nPress Enter to continue...")

    def unfollow_user(self, follower_id, followee_id):
        """
        Unfollow a user.
        """
        try:
            self.db.execute_query(
                'DELETE FROM follows WHERE flwer = ? AND flwee = ?',
                (follower_id, followee_id)
            )
            print("\nYou have unfollowed this user.")
            input("\nPress Enter to continue...")
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            input("\nPress Enter to continue...")

    def view_more_tweets(self, user_id):
        """
        View more tweets from a user (paginated, 5 at a time).
        """
        offset = 0
        
        while True:
            self._clear_screen()
            # Get total tweet count
            total_tweets = self.db.fetch_one(
                'SELECT COUNT(*) FROM tweets WHERE writer_id = ?',
                (user_id,)
            )[0]
            
            if total_tweets == 0:
                print("\nThis user has no tweets.")
                input("\nPress Enter to continue...")
                return
            
            # Get tweets with pagination
            tweets = self.db.fetch_all(
                '''
                SELECT tid, tdate, ttime, text
                FROM tweets
                WHERE writer_id = ?
                ORDER BY tdate DESC, ttime DESC
                LIMIT 5 OFFSET ?
                ''',
                (user_id, offset)
            )
            
            if not tweets:
                print("\nNo more tweets to display.")
                input("\nPress Enter to continue...")
                return
            
            print("\n--- More Tweets ---")
            for i, (tid, tdate, ttime, text) in enumerate(tweets, 1):
                print(f"   {i}. tid: {tid}, date: {tdate}, time: {ttime}, text: \"{text}\"")
            
            # Navigation options
            if offset > 0:
                if offset + 5 < total_tweets:
                    choice = input("\nPrevious page? (p), Next page? (n), Go back? (b): ").strip().lower()
                else:
                    choice = input("\nPrevious page? (p), Go back? (b): ").strip().lower()
            else:
                if offset + 5 < total_tweets:
                    choice = input("\nNext page? (n), Go back? (b): ").strip().lower()
                else:
                    choice = input("\nGo back? (b): ").strip().lower()
            
            if choice == 'p' and offset > 0:
                offset -= 5
            elif choice == 'n' and offset + 5 < total_tweets:
                offset += 5
            elif choice == 'b':
                self._clear_screen()
                return
            else:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")
                self._clear_screen()