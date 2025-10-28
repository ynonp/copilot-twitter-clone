# Twitter Clone

A fully functional Twitter clone built with Django and vanilla JavaScript. This application uses in-memory storage (no database) and supports all core Twitter features.

## Features

- ✅ **User Authentication** - Login/logout functionality
- ✅ **Tweet Creation** - Post tweets up to 280 characters
- ✅ **Follow/Unfollow** - Follow and unfollow other users
- ✅ **Retweet** - Retweet other users' tweets
- ✅ **Public Feed** - View all tweets and retweets in real-time
- ✅ **In-Memory Storage** - No database required, all data stored in memory
- ✅ **Pure HTML/CSS/JavaScript** - No frontend frameworks

## Demo Users

Three demo users are pre-configured:

- Username: `alice`, Password: `password123`
- Username: `bob`, Password: `password123`
- Username: `charlie`, Password: `password123`

## Installation & Setup

1. Install Django:
```bash
pip install django
```

2. Run the development server:
```bash
python manage.py runserver
```

3. Open your browser and navigate to `http://localhost:8000`

## Usage

1. **Login**: Use one of the demo users to login
2. **Tweet**: Type your message in the text area and click "Tweet"
3. **Follow**: Click the "Follow" button on other users' tweets
4. **Retweet**: Click the "Retweet" button to share another user's tweet
5. **Feed**: The feed automatically refreshes every 5 seconds to show new content

## Technical Details

- **Backend**: Django 5.2.7
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Storage**: In-memory (session-based with signed cookies)
- **No Database**: All data is stored in memory and resets on server restart

## API Endpoints

- `POST /api/login/` - Authenticate user
- `POST /api/logout/` - Logout user
- `POST /api/tweet/` - Create a tweet
- `POST /api/follow/` - Follow a user
- `POST /api/unfollow/` - Unfollow a user
- `POST /api/retweet/` - Retweet a tweet
- `GET /api/feed/` - Get public feed
- `GET /api/user/` - Get current user info

## Screenshots

### Login Page
![Login Page](https://github.com/user-attachments/assets/887a9dd2-1cc8-49c8-98a4-11b09dca5bf3)

### Main Feed
![Main Feed](https://github.com/user-attachments/assets/a094c74f-57da-49a8-94e2-ee4c5332bce6)

## Notes

- Data is stored in memory and will be lost when the server restarts
- The application uses signed cookie sessions for authentication
- Character limit for tweets is 280 characters (like Twitter)
- The feed auto-refreshes every 5 seconds