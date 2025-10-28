"""
In-memory storage for Twitter clone.
No persistent database - all data is stored in memory.
"""
from datetime import datetime
from typing import Dict, List, Optional
import uuid


class InMemoryStorage:
    """Singleton class to store all application data in memory"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize storage structures"""
        self.users: Dict[str, Dict] = {}  # username -> user data
        self.tweets: Dict[str, Dict] = {}  # tweet_id -> tweet data
        self.follows: Dict[str, set] = {}  # username -> set of followed usernames
        self.retweets: Dict[str, Dict] = {}  # retweet_id -> retweet data
        self.sessions: Dict[str, str] = {}  # session_id -> username
        
        # Create some default users for testing
        self._create_default_users()
    
    def _create_default_users(self):
        """Create some default users for easy testing"""
        default_users = [
            {'username': 'alice', 'password': 'password123', 'display_name': 'Alice'},
            {'username': 'bob', 'password': 'password123', 'display_name': 'Bob'},
            {'username': 'charlie', 'password': 'password123', 'display_name': 'Charlie'},
        ]
        for user in default_users:
            self.create_user(user['username'], user['password'], user['display_name'])
    
    def create_user(self, username: str, password: str, display_name: str) -> bool:
        """Create a new user"""
        if username in self.users:
            return False
        self.users[username] = {
            'username': username,
            'password': password,
            'display_name': display_name,
            'created_at': datetime.now()
        }
        self.follows[username] = set()
        return True
    
    def authenticate(self, username: str, password: str) -> bool:
        """Authenticate a user"""
        user = self.users.get(username)
        if user and user['password'] == password:
            return True
        return False
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user data"""
        return self.users.get(username)
    
    def create_session(self, username: str) -> str:
        """Create a session for a user"""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = username
        return session_id
    
    def get_session_user(self, session_id: str) -> Optional[str]:
        """Get username from session"""
        return self.sessions.get(session_id)
    
    def delete_session(self, session_id: str):
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
    
    def create_tweet(self, username: str, content: str) -> str:
        """Create a new tweet"""
        tweet_id = str(uuid.uuid4())
        self.tweets[tweet_id] = {
            'id': tweet_id,
            'username': username,
            'content': content,
            'created_at': datetime.now(),
            'is_retweet': False
        }
        return tweet_id
    
    def create_retweet(self, username: str, original_tweet_id: str) -> Optional[str]:
        """Create a retweet"""
        if original_tweet_id not in self.tweets:
            return None
        
        retweet_id = str(uuid.uuid4())
        self.retweets[retweet_id] = {
            'id': retweet_id,
            'username': username,
            'original_tweet_id': original_tweet_id,
            'created_at': datetime.now()
        }
        return retweet_id
    
    def get_tweet(self, tweet_id: str) -> Optional[Dict]:
        """Get a tweet by ID"""
        return self.tweets.get(tweet_id)
    
    def get_all_tweets(self) -> List[Dict]:
        """Get all tweets and retweets sorted by time (newest first)"""
        # Combine tweets and retweets
        all_items = []
        
        # Add regular tweets
        for tweet in self.tweets.values():
            all_items.append({
                'type': 'tweet',
                'data': tweet,
                'created_at': tweet['created_at']
            })
        
        # Add retweets
        for retweet in self.retweets.values():
            original_tweet = self.tweets.get(retweet['original_tweet_id'])
            if original_tweet:
                all_items.append({
                    'type': 'retweet',
                    'data': retweet,
                    'original_tweet': original_tweet,
                    'created_at': retweet['created_at']
                })
        
        # Sort by created_at (newest first)
        all_items.sort(key=lambda x: x['created_at'], reverse=True)
        return all_items
    
    def follow(self, follower: str, following: str) -> bool:
        """User follows another user"""
        if follower not in self.users or following not in self.users:
            return False
        if follower == following:
            return False
        self.follows[follower].add(following)
        return True
    
    def unfollow(self, follower: str, following: str) -> bool:
        """User unfollows another user"""
        if follower not in self.follows:
            return False
        if following in self.follows[follower]:
            self.follows[follower].remove(following)
            return True
        return False
    
    def is_following(self, follower: str, following: str) -> bool:
        """Check if follower is following another user"""
        return following in self.follows.get(follower, set())
    
    def get_followers(self, username: str) -> List[str]:
        """Get list of users following this user"""
        followers = []
        for user, following_set in self.follows.items():
            if username in following_set:
                followers.append(user)
        return followers
    
    def get_following(self, username: str) -> List[str]:
        """Get list of users this user follows"""
        return list(self.follows.get(username, set()))


# Global storage instance
storage = InMemoryStorage()
