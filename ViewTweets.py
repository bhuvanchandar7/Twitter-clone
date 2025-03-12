class TweetViewer:
    def __init__(self, db):
        self.db = db

    def view_tweets_from_followed(self, user_id):
        """
        Show tweets and non-spam retweets from followed users.
        Display 5 at a time, allowing the user to see more only if more exist.
        """
        # Check if the user follows anyone
        follow_check = '''
        SELECT COUNT(*) FROM follows WHERE flwer = ?
        '''
        follow_count = self.db.fetch_one(follow_check, (user_id,))[0]

        if follow_count == 0:
            print("\n⚠️ You are not following anyone. Follow users to see their tweets!")
            input("\nPress Enter to Continue...")
            return

        offset = 0  # Start from the first 5 tweets

        while True:
            # Fetch 5 tweets/retweets from followed users
            query = '''
            SELECT 'tweet' AS tweet_type, tid, tdate, ttime
            FROM tweets
            WHERE writer_id IN (
                SELECT flwee FROM follows WHERE flwer = ?
            )
            UNION ALL
            SELECT 'retweet' AS tweet_type, tid, rdate AS tdate, NULL AS ttime
            FROM retweets
            WHERE retweeter_id IN (
                SELECT flwee FROM follows WHERE flwer = ?
            ) AND spam = 0  -- ✅ Filter out spam retweets
            ORDER BY tdate DESC
            LIMIT 5 OFFSET ?;
            '''
            results = self.db.fetch_all(query, (user_id, user_id, offset))

            # If no tweets are found
            if not results and offset == 0:
                print("\n🔹 No tweets available from the users you follow.")
                input("\nPress Enter to Continue...")
                return

            # Display tweets
            for tweet_type, tid, tdate, ttime in results:
                print(f"[{tweet_type.upper()}] TID: {tid} | Date: {tdate} | Time: {ttime if ttime else 'None'}")

            # Check if more tweets exist before asking the user
            next_page_query = '''
            SELECT COUNT(*) FROM (
                SELECT tid FROM tweets WHERE writer_id IN (SELECT flwee FROM follows WHERE flwer = ?)
                UNION ALL
                SELECT tid FROM retweets WHERE retweeter_id IN (SELECT flwee FROM follows WHERE flwer = ?) AND spam = 0
            )
            '''
            total_tweets = self.db.fetch_one(next_page_query, (user_id, user_id))[0]

            if total_tweets >= offset + 5:
                choice = input("\nView more tweets? (y/n): ").strip().lower()
                if choice != 'y':
                    break
            
            choice = input("\nGo back? (y/n): ").strip().lower()
            if choice == 'y':
                break
            # Increase offset to fetch next 5 tweets
            offset += 5