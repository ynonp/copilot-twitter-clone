from django.urls import path
from . import views

app_name = 'twitter'

urlpatterns = [
    path('', views.index, name='index'),
    path('api/login/', views.login, name='login'),
    path('api/logout/', views.logout, name='logout'),
    path('api/tweet/', views.tweet, name='tweet'),
    path('api/follow/', views.follow_user, name='follow'),
    path('api/unfollow/', views.unfollow_user, name='unfollow'),
    path('api/retweet/', views.retweet_tweet, name='retweet'),
    path('api/feed/', views.get_feed, name='feed'),
    path('api/user/', views.get_user_info, name='user_info'),
    path('api/check-following/<str:username>/', views.check_following, name='check_following'),
]
