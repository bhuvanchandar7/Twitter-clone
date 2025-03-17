import sqlite3
import os

class Database:
    def __init__(self, db_name):
        """
        Initialize the Database class with a database connection.
        """
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._enable_foreign_keys()
        self._create_tables()

    def _enable_foreign_keys(self):
        """
        Enable foreign key constraints in SQLite.
        """
        self.cursor.execute('PRAGMA foreign_keys = ON;')
        self.conn.commit()

    def _create_tables(self):
        """
        Create the necessary tables if they don't exist.
        """
        # First create tables without foreign key constraints
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            usr INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            pwd TEXT NOT NULL
        )
        ''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS follows (
            flwer INTEGER,
            flwee INTEGER,
            start_date DATE,
            PRIMARY KEY (flwer, flwee),
            FOREIGN KEY (flwer) REFERENCES users(usr) ON DELETE CASCADE,
            FOREIGN KEY (flwee) REFERENCES users(usr) ON DELETE CASCADE
        )
        ''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS lists (
            owner_id INTEGER,
            lname TEXT,
            PRIMARY KEY (owner_id, lname),
            FOREIGN KEY (owner_id) REFERENCES users(usr) ON DELETE CASCADE
        )
        ''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS tweets (
            tid INTEGER PRIMARY KEY ,
            writer_id INTEGER,
            text TEXT NOT NULL,
            tdate DATE, 
            ttime TIME,
            replyto_tid INTEGER,
            FOREIGN KEY (writer_id) REFERENCES users(usr) ON DELETE CASCADE,
            FOREIGN KEY (replyto_tid) REFERENCES tweets(tid) ON DELETE CASCADE
        )
        ''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS include (
            owner_id INTEGER,
            lname TEXT,
            tid INTEGER,
            PRIMARY KEY (owner_id, lname, tid),
            FOREIGN KEY (owner_id, lname) REFERENCES lists(owner_id, lname) ON DELETE CASCADE,
            FOREIGN KEY (tid) REFERENCES tweets(tid) ON DELETE CASCADE
        )
        ''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS retweets (
            tid INTEGER,
            retweeter_id INTEGER, 
            writer_id INTEGER, 
            spam INTEGER,
            rdate DATE,
            PRIMARY KEY (tid, retweeter_id),
            FOREIGN KEY (tid) REFERENCES tweets(tid) ON DELETE CASCADE,
            FOREIGN KEY (retweeter_id) REFERENCES users(usr) ON DELETE CASCADE,
            FOREIGN KEY (writer_id) REFERENCES users(usr) ON DELETE CASCADE
        )
        ''')

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS hashtag_mentions (
            tid INTEGER,
            term TEXT,
            PRIMARY KEY (tid, term),
            FOREIGN KEY (tid) REFERENCES tweets(tid) ON DELETE CASCADE
        )
        ''')
        self.conn.commit()

    def execute_query(self, query, params=None):
        """
        Execute a SQL query.
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            print(f"Query: {query}")
            if params:
                print(f"Params: {params}")
            self.conn.rollback()
            raise

    def fetch_one(self, query, params=None):
        """
        Fetch a single row from the database.
        """
        if params:
            self.cursor.execute(query, params)
        else:
            self.cursor.execute(query)
        return self.cursor.fetchone()

    def fetch_all(self, query, params=None):
        """
        Fetch all rows from the database.
        """
        if params:
            self.cursor.execute(query, params)
        else:
            self.cursor.execute(query)
        return self.cursor.fetchall()

    def close(self):
        """
        Close the database connection.
        """
        self.conn.close()