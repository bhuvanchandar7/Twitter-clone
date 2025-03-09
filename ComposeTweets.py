from datetime import datetime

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
        text = input("\nWrite your tweet: ").strip()
        if not text:
            print("Tweet cannot be empty!")
            return

        # Get current date and time
        tdate = datetime.now().strftime("%Y-%m-%d")
        ttime = datetime.now().strftime("%H:%M:%S")

        # Insert tweet into database
        query = '''
        INSERT INTO tweets (writer_id, text, tdate, ttime, replyto_tid)
        VALUES (?, ?, ?, ?, ?)
        '''
        self.db.execute_query(query, (user_id, text, tdate, ttime, replyto_tid))

        # Get the last inserted tweet ID (tid)
        tweet_id = self.db.fetch_one("SELECT last_insert_rowid();")[0]

        # Extract hashtags and store them
        hashtags = self.extract_hashtags(text)
        if hashtags:
            self.add_hashtags(tweet_id, hashtags)

        if replyto_tid:
            print(f"Reply posted successfully! (Tweet ID: {tweet_id})")
        else:
            print(f"Tweet posted successfully! (Tweet ID: {tweet_id})")

    def extract_hashtags(self, text):
        """
        Extracts hashtags from tweet text (case-insensitive).
        """
        return list(set(word[1:].lower() for word in text.split() if word.startswith("#")))

    def add_hashtags(self, tweet_id, hashtags):
        """
        Adds hashtags to the database.
        """
        for tag in hashtags:
            query = "INSERT INTO hashtag_mentions (tid, term) VALUES (?, ?)"
            self.db.execute_query(query, (tweet_id, tag))