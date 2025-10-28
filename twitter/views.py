from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .storage import storage


def get_current_user(request):
    """Get current logged-in user from session"""
    session_id = request.session.get('session_id')
    if session_id:
        return storage.get_session_user(session_id)
    return None


def index(request):
    """Main page showing public feed"""
    current_user = get_current_user(request)
    return render(request, 'twitter/index.html', {
        'current_user': current_user
    })


@csrf_exempt
@require_http_methods(["POST"])
def login(request):
    """Login endpoint"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({'error': 'Username and password required'}, status=400)
        
        if storage.authenticate(username, password):
            session_id = storage.create_session(username)
            request.session['session_id'] = session_id
            return JsonResponse({'success': True, 'username': username})
        else:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def logout(request):
    """Logout endpoint"""
    session_id = request.session.get('session_id')
    if session_id:
        storage.delete_session(session_id)
        del request.session['session_id']
    return JsonResponse({'success': True})


@csrf_exempt
@require_http_methods(["POST"])
def tweet(request):
    """Create a new tweet"""
    current_user = get_current_user(request)
    if not current_user:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        content = data.get('content', '').strip()
        
        if not content:
            return JsonResponse({'error': 'Tweet content required'}, status=400)
        
        if len(content) > 280:
            return JsonResponse({'error': 'Tweet must be 280 characters or less'}, status=400)
        
        tweet_id = storage.create_tweet(current_user, content)
        return JsonResponse({
            'success': True,
            'tweet_id': tweet_id
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def follow_user(request):
    """Follow a user"""
    current_user = get_current_user(request)
    if not current_user:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        username_to_follow = data.get('username')
        
        if not username_to_follow:
            return JsonResponse({'error': 'Username required'}, status=400)
        
        if storage.follow(current_user, username_to_follow):
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'error': 'Cannot follow user'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def unfollow_user(request):
    """Unfollow a user"""
    current_user = get_current_user(request)
    if not current_user:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        username_to_unfollow = data.get('username')
        
        if not username_to_unfollow:
            return JsonResponse({'error': 'Username required'}, status=400)
        
        if storage.unfollow(current_user, username_to_unfollow):
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'error': 'Not following user'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def retweet_tweet(request):
    """Retweet a tweet"""
    current_user = get_current_user(request)
    if not current_user:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        tweet_id = data.get('tweet_id')
        
        if not tweet_id:
            return JsonResponse({'error': 'Tweet ID required'}, status=400)
        
        retweet_id = storage.create_retweet(current_user, tweet_id)
        if retweet_id:
            return JsonResponse({'success': True, 'retweet_id': retweet_id})
        else:
            return JsonResponse({'error': 'Tweet not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def get_feed(request):
    """Get public feed with all tweets and retweets"""
    try:
        current_user = get_current_user(request)
        all_items = storage.get_all_tweets()
        
        # Format items for JSON response
        feed_items = []
        for item in all_items:
            if item['type'] == 'tweet':
                tweet = item['data']
                user = storage.get_user(tweet['username'])
                feed_items.append({
                    'type': 'tweet',
                    'id': tweet['id'],
                    'username': tweet['username'],
                    'display_name': user['display_name'] if user else tweet['username'],
                    'content': tweet['content'],
                    'created_at': tweet['created_at'].isoformat(),
                })
            elif item['type'] == 'retweet':
                retweet = item['data']
                original = item['original_tweet']
                retweeter = storage.get_user(retweet['username'])
                original_user = storage.get_user(original['username'])
                feed_items.append({
                    'type': 'retweet',
                    'id': retweet['id'],
                    'retweeted_by': retweet['username'],
                    'retweeted_by_display': retweeter['display_name'] if retweeter else retweet['username'],
                    'original_tweet_id': original['id'],
                    'username': original['username'],
                    'display_name': original_user['display_name'] if original_user else original['username'],
                    'content': original['content'],
                    'created_at': retweet['created_at'].isoformat(),
                })
        
        return JsonResponse({
            'feed': feed_items,
            'current_user': current_user
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def get_user_info(request):
    """Get information about current user"""
    current_user = get_current_user(request)
    if not current_user:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    user = storage.get_user(current_user)
    if not user:
        return JsonResponse({'error': 'User not found'}, status=404)
    
    following = storage.get_following(current_user)
    followers = storage.get_followers(current_user)
    
    return JsonResponse({
        'username': user['username'],
        'display_name': user['display_name'],
        'following': following,
        'followers': followers,
        'following_count': len(following),
        'followers_count': len(followers)
    })


@require_http_methods(["GET"])
def check_following(request, username):
    """Check if current user is following a specific user"""
    current_user = get_current_user(request)
    if not current_user:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    is_following = storage.is_following(current_user, username)
    return JsonResponse({'is_following': is_following})
