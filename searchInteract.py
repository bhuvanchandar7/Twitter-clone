"""
combines both user and tweet search functionality, allowing users to:

Search for users by keyword and view their profiles
Search for tweets (supporting both regular keywords and hashtags)
Interact with tweets (view statistics, reply, retweet, add to favorites)
Follow/unfollow users
View paginated tweet lists (5 at a time)
"""
class SearchInteract:
    def __init__(self, db):
        """
        Initialize SearchInteract with a database instance.
        Handles both user and tweet searching functionality.
        """
        self.db = db
        self.compose_tweet = None  # Will be set by main application

    def set_tweet_composer(self, compose_tweet):
        """
        Set the tweet composer from ComposeTweets.py
        """
        self.compose_tweet = compose_tweet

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
            input("\nPress Enter to continue...")
            return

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
            input("\nPress Enter to continue...")
            return

        offset = 0
        total_users = len(results)

        while True:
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
                    choice = int(input("\nSelect a user to view details (or 0 to go back): "))
                    if choice == 0:
                        return
                    
                    if 1 <= choice <= min(5, end_idx - offset):
                        selected_user_id = results[offset + choice - 1][0]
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
                choice = int(input("\nEnter your choice (1-3): "))
                
                if choice == 1:
                    if not is_following:
                        self.follow_user(current_user_id, selected_user_id)
                    else:
                        self.unfollow_user(current_user_id, selected_user_id)
                    return
                elif choice == 2:
                    self.view_more_tweets(selected_user_id)
                    return
                elif choice == 3:
                    return
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a number.")

    #----------------------- TWEET SEARCH FUNCTIONALITY -----------------------#

    def search_tweets(self, user_id):
        """
        Search for tweets based on keywords.
        Keywords can be hashtags (prefixed with #) or regular words.
        Display 5 tweets at a time.
        """
        keywords_input = input("\nEnter one or more keywords (separated by commas): ").strip()
        if not keywords_input:
            print("Search keywords cannot be empty!")
            input("\nPress Enter to continue...")
            return

        # Parse the keywords
        keywords = [k.strip() for k in keywords_input.split(',') if k.strip()]
        
        if not keywords:
            print("No valid keywords provided.")
            input("\nPress Enter to continue...")
            return

        # Build the SQL query
        hashtag_params = []
        text_params = []
        
        for keyword in keywords:
            if keyword.startswith('#'):
                # Hashtag search (use hashtag_mentions table)
                hashtag = keyword[1:].lower()  # Remove # and convert to lowercase
                hashtag_params.append(hashtag)
            else:
                # Regular text search
                text_params.append(f'%{keyword}%')

        # Build the query parts
        query_parts = []
        query_params = []
        
        if hashtag_params:
            hashtag_placeholders = ', '.join(['?' for _ in hashtag_params])
            query_parts.append(f"""
            SELECT DISTINCT t.tid, t.writer_id, t.tdate, t.ttime, t.text
            FROM tweets t
            JOIN hashtag_mentions h ON t.tid = h.tid
            WHERE LOWER(h.term) IN ({hashtag_placeholders})
            """)
            query_params.extend(hashtag_params)
        
        if text_params:
            text_conditions = ' OR '.join(['LOWER(t.text) LIKE LOWER(?)' for _ in text_params])
            query_parts.append(f"""
            SELECT t.tid, t.writer_id, t.tdate, t.ttime, t.text
            FROM tweets t
            WHERE {text_conditions}
            """)
            query_params.extend(text_params)
        
        # Combine the queries with UNION
        if not query_parts:
            print("No valid search conditions generated.")
            input("\nPress Enter to continue...")
            return

        final_query = " UNION ".join(query_parts) + " ORDER BY tdate DESC, ttime DESC"
        
        # Execute the search
        results = self.db.fetch_all(final_query, query_params)
        
        if not results:
            print(f"\nNo tweets found matching your keywords: {keywords_input}")
            input("\nPress Enter to continue...")
            return

        # Display results with pagination
        self.display_tweet_results(user_id, results)

    def display_tweet_results(self, user_id, results):
        """
        Display tweet search results with pagination (5 at a time).
        Allow selecting a tweet to see stats, reply, retweet, or add to favorites.
        """
        offset = 0
        total_tweets = len(results)
        
        while True:
            print("\n--- Search Results ---")
            # Display 5 tweets at a time
            end_idx = min(offset + 5, total_tweets)
            
            for i, (tid, writer_id, tdate, ttime, text) in enumerate(results[offset:end_idx], 1):
                print(f"   {i}. tid: {tid}, writer_id: {writer_id}, date: {tdate}, time: {ttime}")
                print(f"      text: \"{text}\"")
                print()
            
            # Check if there are more tweets to display
            if end_idx < total_tweets:
                show_more = input("\nShow more tweets? (y/n): ").strip().lower()
                if show_more == 'y':
                    offset += 5
                    continue
            
            # Allow selecting a tweet
            while True:
                try:
                    choice = int(input("\nSelect a tweet for more options (or 0 to go back): "))
                    if choice == 0:
                        return
                    
                    if 1 <= choice <= min(5, end_idx - offset):
                        selected_tweet = results[offset + choice - 1]
                        self.tweet_options(user_id, selected_tweet)
                        return  # Return to the search menu after handling tweet options
                    else:
                        print("Invalid choice. Please try again.")
                except ValueError:
                    print("Please enter a number.")

    def tweet_options(self, user_id, tweet_data):
        """
        Show options for a selected tweet:
        - View statistics
        - Reply to tweet
        - Retweet
        - Add to favorites list
        - Go back
        """
        tid, writer_id, tdate, ttime, text = tweet_data
        
        print(f"\n--- Tweet Options for tid: {tid} ---")
        print(f"Writer: {writer_id}")
        print(f"Date: {tdate}, Time: {ttime}")
        print(f"Text: \"{text}\"")
        
        while True:
            print("\n1. View tweet statistics")
            print("2. Reply to this tweet")
            print("3. Retweet")
            print("4. Add to favorites list")
            print("5. Go back")
            
            try:
                choice = int(input("\nEnter your choice (1-5): "))
                
                if choice == 1:
                    self.view_tweet_statistics(tid)
                elif choice == 2:
                    if self.compose_tweet:
                        self.compose_tweet.post_tweet(user_id, tid)
                    else:
                        print("\nTweet composer not available. Please try again later.")
                        input("\nPress Enter to continue...")
                elif choice == 3:
                    self.retweet(user_id, tid, writer_id)
                elif choice == 4:
                    self.add_to_favorites(user_id, tid)
                elif choice == 5:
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

    def view_tweet_statistics(self, tid):
        """
        View statistics about the tweet:
        - Number of retweets
        - Number of replies
        """
        # Count retweets
        retweet_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM retweets WHERE tid = ?',
            (tid,)
        )[0]
        
        # Count replies
        reply_count = self.db.fetch_one(
            'SELECT COUNT(*) FROM tweets WHERE replyto_tid = ?',
            (tid,)
        )[0]
        
        print("\n--- Tweet Statistics ---")
        print(f"Number of retweets: {retweet_count}")
        print(f"Number of replies: {reply_count}")
        input("\nPress Enter to continue...")

    def retweet(self, user_id, tid, writer_id):
        """
        Retweet a tweet (add to retweets table).
        """
        from datetime import date
        
        # Check if already retweeted
        existing_retweet = self.db.fetch_one(
            'SELECT 1 FROM retweets WHERE tid = ? AND retweeter_id = ?',
            (tid, user_id)
        )
        
        if existing_retweet:
            print("\nYou have already retweeted this tweet.")
            input("\nPress Enter to continue...")
            return
        
        # Add retweet
        try:
            today = date.today().strftime("%Y-%m-%d")
            self.db.execute_query(
                'INSERT INTO retweets (tid, retweeter_id, writer_id, spam, rdate) VALUES (?, ?, ?, ?, ?)',
                (tid, user_id, writer_id, 0, today)  # spam = 0 (not spam)
            )
            print("\nTweet retweeted successfully!")
            input("\nPress Enter to continue...")
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            input("\nPress Enter to continue...")

    def add_to_favorites(self, user_id, tid):
        """
        Add a tweet to a favorite list.
        """
        # Get user's favorite lists
        lists = self.db.fetch_all(
            'SELECT lname FROM lists WHERE owner_id = ?',
            (user_id,)
        )
        
        if not lists:
            # No lists exist, create one
            print("\nYou don't have any favorite lists. Let's create one.")
            list_name = input("Enter a name for your new favorite list: ").strip()
            
            if not list_name:
                print("List name cannot be empty.")
                input("\nPress Enter to continue...")
                return
            
            try:
                self.db.execute_query(
                    'INSERT INTO lists (owner_id, lname) VALUES (?, ?)',
                    (user_id, list_name)
                )
                print(f"\nList '{list_name}' created successfully.")
                
                # Add tweet to the new list
                try:
                    self.db.execute_query(
                        'INSERT INTO include (owner_id, lname, tid) VALUES (?, ?, ?)',
                        (user_id, list_name, tid)
                    )
                    print(f"\nTweet added to list '{list_name}' successfully!")
                    input("\nPress Enter to continue...")
                except Exception as e:
                    print(f"\nAn error occurred: {e}")
                    input("\nPress Enter to continue...")
                
            except Exception as e:
                print(f"\nAn error occurred: {e}")
                input("\nPress Enter to continue...")
            
            return
        
        # Show existing lists
        print("\nYour favorite lists:")
        for i, (lname,) in enumerate(lists, 1):
            print(f"{i}. {lname}")
        print(f"{len(lists) + 1}. Create a new list")
        
        # Let user choose a list
        try:
            choice = int(input("\nSelect a list to add the tweet to: "))
            
            if choice == len(lists) + 1:
                # Create a new list
                list_name = input("Enter a name for your new favorite list: ").strip()
                
                if not list_name:
                    print("List name cannot be empty.")
                    input("\nPress Enter to continue...")
                    return
                
                try:
                    self.db.execute_query(
                        'INSERT INTO lists (owner_id, lname) VALUES (?, ?)',
                        (user_id, list_name)
                    )
                    print(f"\nList '{list_name}' created successfully.")
                    
                    # Add tweet to the new list
                    try:
                        self.db.execute_query(
                            'INSERT INTO include (owner_id, lname, tid) VALUES (?, ?, ?)',
                            (user_id, list_name, tid)
                        )
                        print(f"\nTweet added to list '{list_name}' successfully!")
                        input("\nPress Enter to continue...")
                    except Exception as e:
                        print(f"\nAn error occurred: {e}")
                        input("\nPress Enter to continue...")
                except Exception as e:
                    print(f"\nAn error occurred: {e}")
                    input("\nPress Enter to continue...")
                
                return
            elif 1 <= choice <= len(lists):
                selected_list = lists[choice - 1][0]
                
                # Check if tweet is already in the list
                existing_entry = self.db.fetch_one(
                    'SELECT 1 FROM include WHERE owner_id = ? AND lname = ? AND tid = ?',
                    (user_id, selected_list, tid)
                )
                
                if existing_entry:
                    print(f"\nThis tweet is already in the list '{selected_list}'.")
                    input("\nPress Enter to continue...")
                    return
                
                # Add tweet to the selected list
                try:
                    self.db.execute_query(
                        'INSERT INTO include (owner_id, lname, tid) VALUES (?, ?, ?)',
                        (user_id, selected_list, tid)
                    )
                    print(f"\nTweet added to list '{selected_list}' successfully!")
                    input("\nPress Enter to continue...")
                except Exception as e:
                    print(f"\nAn error occurred: {e}")
                    input("\nPress Enter to continue...")
            else:
                print("Invalid choice.")
                input("\nPress Enter to continue...")
        except ValueError:
            print("Please enter a number.")
            input("\nPress Enter to continue...")