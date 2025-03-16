import os
from tabulate import tabulate

class TweetViewer:
    def __init__(self, db):
        self.db = db

    def _clear_screen(self):
        """ Clear the terminal screen. """
        os.system('cls' if os.name == 'nt' else 'clear')

    def view_tweets_from_followed(self, user_id):
        """
        Show tweets and non-spam retweets from followed users in a table format.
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
        total_tweets = 0  # Track the total number of tweets available

        while True:
            self._clear_screen()  # ✅ Clear screen before showing new tweets
            print("\n📢 Tweets from Followed Users:\n")

            # Fetch 5 tweets/retweets from followed users
            query = '''
            SELECT 'Tweet' AS Type, tweets.tid AS ID, users.name AS User, tweets.tdate AS Date, tweets.ttime AS Time, 
                   COALESCE(tweets.text, 'No content') AS Content
            FROM tweets
            JOIN users ON tweets.writer_id = users.usr
            WHERE writer_id IN (
                SELECT flwee FROM follows WHERE flwer = ?
            )
            UNION ALL
            SELECT 'Retweet' AS Type, retweets.tid AS ID, users.name AS User, retweets.rdate AS Date, NULL AS Time, 
                   COALESCE(tweets.text, 'No content') AS Content
            FROM retweets
            JOIN tweets ON retweets.tid = tweets.tid
            JOIN users ON tweets.writer_id = users.usr
            WHERE retweeter_id IN (
                SELECT flwee FROM follows WHERE flwer = ?
            ) AND spam = 0  -- ✅ Filter out spam retweets
            ORDER BY Date DESC
            LIMIT 5 OFFSET ?;
            '''
            results = self.db.fetch_all(query, (user_id, user_id, offset))

            # If no tweets are found
            if not results and offset == 0:
                print("\n🔹 No tweets available from the users you follow.")
                input("\nPress Enter to Continue...")
                return

            # Define headers with centered alignment
            headers = ["Type", "Tweet ID", "User Name", "Date", "Time", "Tweet"]
            centered_headers = [header.center(15) for header in headers]  # Center headers only

            # Display tweets in a table
            print(tabulate(results, headers=centered_headers, tablefmt="grid"))

            # Get total number of tweets only once
            if total_tweets == 0:
                next_page_query = '''
                SELECT COUNT(*) FROM (
                    SELECT tweets.tid FROM tweets WHERE writer_id IN (SELECT flwee FROM follows WHERE flwer = ?)
                    UNION ALL
                    SELECT retweets.tid FROM retweets WHERE retweeter_id IN (SELECT flwee FROM follows WHERE flwer = ?) AND spam = 0
                )
                '''
                total_tweets = self.db.fetch_one(next_page_query, (user_id, user_id))[0]

            # Show "See previous tweets?" only if we are on page 2 or later
            if offset >= 5:
                choice = input("\nSee previous tweets? (p), View more tweets? (y), Go back? (n): ").strip().lower()
            else:
                choice = input("\nView more tweets? (y), Go back? (n): ").strip().lower()

            if choice == 'y':
                if offset + 5 < total_tweets:
                    offset += 5  # Increase offset to fetch next 5 tweets
                else:
                    print("\n✅ No more tweets available.")
                    input("\nPress Enter to Continue...")
                    break  # No more tweets to show
            elif choice == 'p' and offset >= 5:
                offset -= 5  # Go back to previous tweets
            elif choice == 'n':
                break
