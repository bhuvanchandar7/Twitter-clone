"""
handles user profile management and favorite lists functionality:

List followers with pagination support
View follower details
Manage favorite lists (create, rename, delete)
Add/remove tweets from lists
Follow/unfollow users
View tweet details
"""
from datetime import date

class UserManagement:
    def __init__(self, db):
        """
        Initialize UserManagement with a database instance.
        Handles user profiles, followers, and favorite lists.
        """
        self.db = db

    #----------------------- USER PROFILE FUNCTIONALITY -----------------------#
    
    def list_followers(self, user_id):
        """
        List all users who follow the current user.
        Display 5 at a time.
        Allow selecting a follower to see more details.
        """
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
            return
        
        offset = 0
        total_followers = len(followers)
        
        while True:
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
                    return
                
                if 1 <= choice <= min(5, end_idx - offset):
                    selected_follower_id = followers[offset + choice - 1][0]
                    self.view_follower_details(user_id, selected_follower_id)
                else:
                    print("Invalid choice. Please try again.")
                    input("\nPress Enter to continue...")
            except ValueError:
                print("Please enter a number.")
                input("\nPress Enter to continue...")

    def view_follower_details(self, current_user_id, follower_id):
        """
        View details of a selected follower including:
        - Number of tweets
        - Number of followers
        - Number of following
        - Recent tweets (up to 3)
        - Options to follow or see more tweets
        """
        # Get follower information
        follower_info = self.db.fetch_one('SELECT usr, name, email FROM users WHERE usr = ?', (follower_id,))
        
        if not follower_info:
            print("\nUser not found.")
            input("\nPress Enter to continue...")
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
                    return
                else:
                    print("Invalid choice. Please try again.")
                    input("\nPress Enter to continue...")
            except ValueError:
                print("Please enter a number.")
                input("\nPress Enter to continue...")

    #----------------------- FAVORITE LISTS FUNCTIONALITY -----------------------#

    def list_favorite_lists(self, user_id):
        """
        List all favorite lists for the current user and their contents.
        """
        # Get all favorite lists for the user
        lists_query = '''
        SELECT lname
        FROM lists
        WHERE owner_id = ?
        ORDER BY lname
        '''
        lists = self.db.fetch_all(lists_query, (user_id,))
        
        if not lists:
            print("\nYou don't have any favorite lists.")
            print("\n1. Create a new list")
            print("2. Go back")
            
            choice = input("\nEnter your choice (1-2): ").strip()
            
            if choice == '1':
                self.create_new_list(user_id)
            return
        
        print("\n--- Your Favorite Lists ---")
        
        for i, (lname,) in enumerate(lists, 1):
            # Get tweets in this list
            tweets_query = '''
            SELECT t.tid
            FROM include i
            JOIN tweets t ON i.tid = t.tid
            WHERE i.owner_id = ? AND i.lname = ?
            ORDER BY t.tdate DESC, t.ttime DESC
            '''
            tweets = self.db.fetch_all(tweets_query, (user_id, lname))
            
            tweet_ids = [str(tid[0]) for tid in tweets]
            
            print(f"\nList {i}: {lname}")
            if tweet_ids:
                print(f"    Tweets: {', '.join(tweet_ids)}")
            else:
                print("    No tweets in this list")
        
        print("\n1. Create a new list")
        print("2. View/Manage a list")
        print("3. Go back")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            self.create_new_list(user_id)
        elif choice == '2':
            self.manage_list(user_id, lists)
            
    def create_new_list(self, user_id):
        """
        Create a new favorite list.
        """
        list_name = input("\nEnter name for the new list: ").strip()
        
        if not list_name:
            print("List name cannot be empty.")
            input("\nPress Enter to continue...")
            return
        
        # Check if list name already exists
        existing_list = self.db.fetch_one(
            'SELECT 1 FROM lists WHERE owner_id = ? AND lname = ?',
            (user_id, list_name)
        )
        
        if existing_list:
            print(f"\nA list named '{list_name}' already exists.")
            input("\nPress Enter to continue...")
            return
        
        # Create the new list
        try:
            self.db.execute_query(
                'INSERT INTO lists (owner_id, lname) VALUES (?, ?)',
                (user_id, list_name)
            )
            print(f"\nList '{list_name}' created successfully!")
            input("\nPress Enter to continue...")
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            input("\nPress Enter to continue...")

    def manage_list(self, user_id, lists):
        """
        View and manage a selected favorite list.
        """
        print("\nSelect a list to view/manage:")
        
        for i, (lname,) in enumerate(lists, 1):
            print(f"{i}. {lname}")
        
        try:
            choice = int(input("\nEnter your choice (or 0 to go back): "))
            
            if choice == 0:
                return
            
            if 1 <= choice <= len(lists):
                selected_list = lists[choice - 1][0]
                self.view_list_details(user_id, selected_list)
            else:
                print("Invalid choice.")
                input("\nPress Enter to continue...")
        except ValueError:
            print("Please enter a number.")
            input("\nPress Enter to continue...")

    def view_list_details(self, user_id, list_name):
        """
        View the details of a specific list and provide management options.
        """
        while True:
            # Get tweets in this list with details
            tweets_query = '''
            SELECT i.tid, t.writer_id, u.name, t.tdate, t.ttime, t.text
            FROM include i
            JOIN tweets t ON i.tid = t.tid
            JOIN users u ON t.writer_id = u.usr
            WHERE i.owner_id = ? AND i.lname = ?
            ORDER BY t.tdate DESC, t.ttime DESC
            '''
            tweets = self.db.fetch_all(tweets_query, (user_id, list_name))
            
            print(f"\n--- List: {list_name} ---")
            
            if not tweets:
                print("This list is empty.")
            else:
                for i, (tid, writer_id, writer_name, tdate, ttime, text) in enumerate(tweets, 1):
                    print(f"\n{i}. Tweet ID: {tid}")
                    print(f"   Writer: {writer_name} (ID: {writer_id})")
                    print(f"   Date: {tdate}, Time: {ttime}")
                    print(f"   Text: \"{text}\"")
            
            print("\n1. Remove a tweet from this list")
            print("2. Rename this list")
            print("3. Delete this list")
            print("4. Go back")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                if not tweets:
                    print("\nThe list is empty, no tweets to remove.")
                    input("\nPress Enter to continue...")
                else:
                    self.remove_tweet_from_list(user_id, list_name, tweets)
            elif choice == '2':
                self.rename_list(user_id, list_name)
                return  # Return after renaming as the list name changes
            elif choice == '3':
                if self.delete_list(user_id, list_name):
                    return  # Return after deletion
            elif choice == '4':
                return
            else:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")
                
    def remove_tweet_from_list(self, user_id, list_name, tweets):
        """
        Remove a tweet from the favorite list.
        """
        try:
            tweet_idx = int(input("\nEnter the number of the tweet to remove (or 0 to cancel): "))
            
            if tweet_idx == 0:
                return
            
            if 1 <= tweet_idx <= len(tweets):
                tid = tweets[tweet_idx - 1][0]
                
                # Remove the tweet from the list
                try:
                    self.db.execute_query(
                        'DELETE FROM include WHERE owner_id = ? AND lname = ? AND tid = ?',
                        (user_id, list_name, tid)
                    )
                    print(f"\nTweet (ID: {tid}) removed from list successfully!")
                    input("\nPress Enter to continue...")
                except Exception as e:
                    print(f"\nAn error occurred: {e}")
                    input("\nPress Enter to continue...")
            else:
                print("Invalid tweet number.")
                input("\nPress Enter to continue...")
        except ValueError:
            print("Please enter a number.")
            input("\nPress Enter to continue...")

    def rename_list(self, user_id, old_name):
        """
        Rename a favorite list.
        """
        new_name = input("\nEnter the new name for the list: ").strip()
        
        if not new_name:
            print("List name cannot be empty.")
            input("\nPress Enter to continue...")
            return False
        
        # Check if new name already exists
        existing_list = self.db.fetch_one(
            'SELECT 1 FROM lists WHERE owner_id = ? AND lname = ?',
            (user_id, new_name)
        )
        
        if existing_list:
            print(f"\nA list named '{new_name}' already exists.")
            input("\nPress Enter to continue...")
            return False
        
        # Rename the list
        try:
            # Update the lists table
            self.db.execute_query(
                'UPDATE lists SET lname = ? WHERE owner_id = ? AND lname = ?',
                (new_name, user_id, old_name)
            )
            
            # Update the include table
            self.db.execute_query(
                'UPDATE include SET lname = ? WHERE owner_id = ? AND lname = ?',
                (new_name, user_id, old_name)
            )
            
            print(f"\nList renamed from '{old_name}' to '{new_name}' successfully!")
            input("\nPress Enter to continue...")
            return True
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            input("\nPress Enter to continue...")
            return False

    def delete_list(self, user_id, list_name):
        """
        Delete a favorite list.
        """
        confirm = input(f"\nAre you sure you want to delete the list '{list_name}'? (y/n): ").strip().lower()
        
        if confirm != 'y':
            return False
        
        try:
            # Delete from lists table (this will cascade to include table due to foreign key constraints)
            self.db.execute_query(
                'DELETE FROM lists WHERE owner_id = ? AND lname = ?',
                (user_id, list_name)
            )
            
            print(f"\nList '{list_name}' deleted successfully!")
            input("\nPress Enter to continue...")
            return True
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            input("\nPress Enter to continue...")
            return False
            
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
                return
            else:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")