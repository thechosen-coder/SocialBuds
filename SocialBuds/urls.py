"""
URL configuration for SocialBuds project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
]
path('api/posts/', include('posts.urls')),
from .views import FollowUserView, UnfollowUserView

urlpatterns += [
    path('follow/<int:user_id>/', FollowUserView.as_view()),
    path('unfollow/<int:user_id>/', UnfollowUserView.as_view()),
]
from .views import FeedView

urlpatterns += [
    path('feed/', FeedView.as_view()),
]
from .views import LikePostView, UnlikePostView, CommentPostView

urlpatterns += [
    path('<int:post_id>/like/', LikePostView.as_view()),
    path('<int:post_id>/unlike/', UnlikePostView.as_view()),
    path('<int:post_id>/comment/', CommentPostView.as_view()),
]
from .views import ExploreView

urlpatterns += [
    path('explore/', ExploreView.as_view()),
]
from django.urls import path
from .views import ThreadListView, ThreadDetailView, SendMessageView, StartThreadView

urlpatterns = [
    path('threads/', ThreadListView.as_view()),
    path('threads/<int:thread_id>/', ThreadDetailView.as_view()),
    path('threads/<int:thread_id>/send/', SendMessageView.as_view()),
    path('start/<int:user_id>/', StartThreadView.as_view()),
]
path('api/direct/', include('direct.urls')),
from django.urls import path
from .views import NotificationListView, MarkNotificationReadView

urlpatterns = [
    path('', NotificationListView.as_view()),
    path('<int:pk>/read/', MarkNotificationReadView.as_view()),
]
path('api/notifications/', include('notifications.urls')),
from django.urls import path
from .views import SearchView

urlpatterns = [
    path('', SearchView.as_view()),
]
path('api/search/', include('search.urls')),
from django.urls import path
from .views import CreateStoryView, StoryFeedView

urlpatterns = [
    path('create/', CreateStoryView.as_view()),
    path('feed/', StoryFeedView.as_view()),
]
path('api/stories/', include('stories.urls')),
