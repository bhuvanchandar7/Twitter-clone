import os

class SearchInteract:
    def __init__(self, db):
        """
        Initialize SearchInteract with a database instance.
        Handles both user and tweet searching functionality.
        """
        self.db = db

    def clear_screen(self):
        """
        Clear the terminal screen based on the operating system.
        """
        os.system('cls' if os.name == 'nt' else 'clear')

    #----------------------- USER SEARCH FUNCTIONALITY -----------------------#
    
    def search_users(self, user_id):
        """
        Search for users based on a keyword in their name.
        Display results 5 at a time.
        Allow viewing user details.
        """
        keyword = input("\nEnter a keyword to search for users: ").strip()
        if not keyword:
            print("Search keyword cannot be empty!")
            input("\nPress Enter to try again...")
            return self.search_users(user_id)  # Restart the search process

        # Search for users with the keyword in their name (case-insensitive)
        query = '''
        SELECT usr, name
        FROM users
        WHERE LOWER(name) LIKE LOWER(?)
        ORDER BY LENGTH(name) ASC
        '''
        results = self.db.fetch_all(query, (f'%{keyword}%',))

        if not results:
            print(f"\nNo users found with '{keyword}' in their name.")
            input("\nPress Enter to try again...")
            return self.search_users(user_id)  # Restart the search process

        offset = 0
        total_users = len(results)

        while True:
            self.clear_screen()
            print("\n--- Search Results ---")
            # Display 5 users at a time
            end_idx = min(offset + 5, total_users)
            
            for i, (usr, name) in enumerate(results[offset:end_idx], 1):
                print(f"   {i}. usr: {usr}, name: {name}")
            
            # Check if there are more users to display
            if end_idx < total_users:
                show_more = input("\nShow more? (y/n): ").strip().lower()
                if show_more == 'y':
                    offset += 5
                    continue
            
            # Allow selecting a user
            while True:
                try:
                    choice = input("\nSelect a user to view details (or 0 to go back): ")
                    if choice == '0':
                        return
                    
                    choice = int(choice)
                    if 1 <= choice <= min(5, end_idx - offset):
                        selected_user_id = results[offset + choice - 1][0]
                        self.clear_screen()  # Clear screen when viewing a user
                        self.view_user_details(user_id, selected_user_id)
                        return
                    else:
                        print("Invalid choice. Please try again.")
                except ValueError:
                    print("Please enter a number.")

    def view_user_details(self, current_user_id, selected_user_id):
        """
        View details of a selected user including:
        - Number of tweets
        - Number of followers
        - Number of following
        - Recent tweets (up to 3)
        - Options to follow or see more tweets
        """
        # Get user information
        user_info = self.db.fetch_one('SELECT usr, name, email FROM users WHERE usr = ?', (selected_user_id,))
        
        if not user_info:
            print("\nUser not found.")
            input("\nPress Enter to continue...")
            return
        
        # Count tweets
        tweet_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM tweets WHERE writer_id = ?', 
            (selected_user_id,)
        )[0]
        
        # Count followers
        follower_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM follows WHERE flwee = ?', 
            (selected_user_id,)
        )[0]
        
        # Count following
        following_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM follows WHERE flwer = ?', 
            (selected_user_id,)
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
            (selected_user_id,)
        )
        
        # Check if the current user is already following this user
        is_following = self.db.fetch_one(
            'SELECT 1 FROM follows WHERE flwer = ? AND flwee = ?',
            (current_user_id, selected_user_id)
        )
        
        # Display user details
        print("\n--- User Details ---")
        print(f"User ID: {user_info[0]}")
        print(f"Name: {user_info[1]}")
        print(f"Email: {user_info[2]}")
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
            print("\n   1. Follow this user" if not is_following else "\n   1. Unfollow this user")
            print("   2. See more tweets")
            print("   3. Go back")
            
            try:
                choice = input("\nEnter your choice (1-3): ")
                
                if choice == '1':
                    self.clear_screen()  # Clear screen when following/unfollowing
                    if not is_following:
                        self.follow_user(current_user_id, selected_user_id)
                    else:
                        self.unfollow_user(current_user_id, selected_user_id)
                    # After follow/unfollow, refresh the user details
                    return self.view_user_details(current_user_id, selected_user_id)
                elif choice == '2':
                    self.clear_screen()  # Clear screen when viewing more tweets
                    self.view_more_tweets(selected_user_id)
                    return self.view_user_details(current_user_id, selected_user_id)
                elif choice == '3':
                    self.clear_screen()  # Clear screen when going back
                    return
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a number.")

    #----------------------- UTILITY FUNCTIONS -----------------------#

    def follow_user(self, follower_id, followee_id):
        """
        Follow a user.
        """
        from datetime import date
        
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
            self.clear_screen()  # Clear screen for each page of tweets
            
            # Get total tweet count
            total_tweets = self.db.fetch_one(
                'SELECT COUNT(*) FROM tweets WHERE writer_id = ?',
                (user_id,)
            )[0]
            
            if total_tweets == 0:
                print("\nThis user has no tweets.")
                input("\nPress Enter to continue...")
                self.clear_screen()  # Clear screen before returning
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
                self.clear_screen()  # Clear screen before returning
                return
            
            print("\n--- More Tweets ---")
            for i, (tid, tdate, ttime, text) in enumerate(tweets, 1):
                print(f"   {i}. tid: {tid}, date: {tdate}, time: {ttime}, text: \"{text}\"")
            
            # Navigation options
            navigation_prompt = "\n"
            valid_choices = ['b']  # 'b' is always valid
            
            if offset > 0:
                navigation_prompt += "Previous page (p), "
                valid_choices.append('p')
                
            if offset + 5 < total_tweets:
                navigation_prompt += "Next page (n), "
                valid_choices.append('n')
                
            navigation_prompt += "Go back (b): "
            
            choice = input(navigation_prompt).strip().lower()
            
            if choice == 'p' and 'p' in valid_choices:
                offset -= 5
            elif choice == 'n' and 'n' in valid_choices:
                offset += 5
            elif choice == 'b':
                self.clear_screen()  # Clear screen before returning to user details
                return
            else:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")