from datetime import datetime
#from tabulate import tabulate

class TweetSearch:
    def __init__(self, db, tweet_actions):
        """
        Initialize TweetSearch with a database instance and TweetActions.
        """
        self.db = db
        self.tweet_actions = tweet_actions  # Handles replying, retweeting, adding to favorites 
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