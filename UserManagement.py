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