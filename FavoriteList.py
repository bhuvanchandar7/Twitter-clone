import os

class FavoriteLists:
    def __init__(self, db):
        """
        Initialize FavoriteLists with a database instance.
        Handles creating, renaming, deleting, and managing favorite lists.
        """
        self.db = db

    def _clear_screen(self):
        """
        Clear the terminal screen.
        """
        os.system('cls' if os.name == 'nt' else 'clear')

    def list_favorite_lists(self, user_id):
        """
        List all favorite lists for the current user and their contents.
        Display in the format: List 1: tid1, tid2, tid3
        """
        while True:
            self._clear_screen()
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
                    continue  # Go back to the list screen after creating a new list
                elif choice == '2':
                    return
                else:
                    print("Invalid choice. Please try again.")
                    input("\nPress Enter to continue...")
                    continue
            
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
                
                # Extract tweet IDs
                tweet_ids = [str(tid[0]) for tid in tweets]
                
                # Display list and tweet IDs in the desired format
                if tweet_ids:
                    print(f"List {i}: {', '.join(tweet_ids)}")
                else:
                    print(f"List {i}: No tweets in this list")
            
            print("\n1. Create a new list")
            print("2. View/Manage a list")
            print("3. Go back")
            
            choice = input("\nEnter your choice (1-3): ").strip()
            
            if choice == '1':
                self.create_new_list(user_id)
            elif choice == '2':
                self.manage_list(user_id, lists)
            elif choice == '3':
                return
            else:
                print("Invalid choice. Please try again.")
                input("\nPress Enter to continue...")

    def create_new_list(self, user_id):
        """
        Create a new favorite list.
        """
        self._clear_screen()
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
        self._clear_screen()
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
            self._clear_screen()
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