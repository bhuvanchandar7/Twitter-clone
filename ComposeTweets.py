from datetime import datetime
import sqlite3

class TweetCompose:
    def __init__(self, db):
        """
        Initialize TweetCompose with a database instance.
        """
        self.db = db

    def post_tweet(self, user_id, replyto_tid=None):
        """
        Allows a user to write and post a tweet.
        Supports normal tweets and replies.
        Extracts and stores hashtags.
        """
        try:
            # Verify user exists
            user_exists = self.db.fetch_one("SELECT 1 FROM users WHERE usr = ?", (user_id,))
            if not user_exists:
                print(f"Error: User with ID {user_id} doesn't exist in the database.")
                return False
            
            # If replying to a tweet, verify it exists
            if replyto_tid is not None:
                tweet_exists = self.db.fetch_one("SELECT 1 FROM tweets WHERE tid = ?", (replyto_tid,))
                if not tweet_exists:
                    print(f"Error: Tweet with ID {replyto_tid} doesn't exist in the database.")
                    return False
            
            text = input("\nWrite your tweet: ").strip()
            if not text:
                print("Tweet cannot be empty!")
                return False

            # Get current date and time
            tdate = datetime.now().strftime("%Y-%m-%d")
            ttime = datetime.now().strftime("%H:%M:%S")

            # Generate new tweet ID by finding the highest existing ID and adding 1
            max_id_result = self.db.fetch_one("SELECT MAX(tid) FROM tweets")
            if max_id_result[0] is None:
                # No tweets exist yet, start with ID 1
                new_tid = 1
            else:
                new_tid = max_id_result[0] + 1
            
            # Insert tweet into database
            query = '''
            INSERT INTO tweets (tid, writer_id, text, tdate, ttime, replyto_tid)
            VALUES (?,?, ?, ?, ?, ?)
            '''
            self.db.execute_query(query, (new_tid,user_id, text, tdate, ttime, replyto_tid))

            # Get the last inserted tweet ID (tid)
            tweet_id = self.db.fetch_one("SELECT last_insert_rowid();")[0]

            # Extract hashtags and store them
            hashtags = self.extract_hashtags(text)
            if hashtags:
                self.add_hashtags(new_tid, hashtags)

            if replyto_tid:
                print(f"Reply posted successfully! (Tweet ID: {new_tid})")
            else:
                print(f"Tweet posted successfully! (Tweet ID: {new_tid})")
                
            return True
            
        except sqlite3.Error as e:
            print(f"An error occurred: {e}")
            print(f"User ID: {user_id}, Reply to: {replyto_tid}")
            return False

    def extract_hashtags(self, text):
        """
        Extracts hashtags from tweet text (case-insensitive).
        """
        return list(set(word[1:].lower() for word in text.split() if word.startswith("#")))

    def add_hashtags(self, tweet_id, hashtags):
        """
        Adds hashtags to the database.
        """
        try:
            for tag in hashtags:
                query = "INSERT INTO hashtag_mentions (tid, term) VALUES (?, ?)"
                self.db.execute_query(query, (tweet_id, tag))
        except sqlite3.Error as e:
            print(f"Error adding hashtag: {e}")
            print(f"Tweet ID: {tweet_id}, Hashtags: {hashtags}")