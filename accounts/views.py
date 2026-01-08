from django.shortcuts import render

# Create your views here.
from rest_framework import generics, permissions
from .models import Post
from .serializers import PostSerializer

class CreatePostView(generics.CreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
from django.urls import path
from .views import CreatePostView

urlpatterns = [
    path('create/', CreatePostView.as_view()),
]
from rest_framework import generics, permissions
from .models import Post
from .serializers import PostSerializer
from accounts.models import Follow

class FeedView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        following_ids = Follow.objects.filter(
            follower=self.request.user
        ).values_list('following_id', flat=True)

        return Post.objects.filter(
            user_id__in=list(following_ids) + [self.request.user.id]
        ).order_by('-created_at')
class LikePostView(generics.CreateAPIView):
    serializer_class = LikeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        post_id = kwargs.get('post_id')

        like, created = Like.objects.get_or_create(
            user=request.user,
            post_id=post_id
        )

        if not created:
            return Response({"message": "Already liked"}, status=200)

        return Response({"message": "Post liked"}, status=201)


class UnlikePostView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, *args, **kwargs):
        post_id = kwargs.get('post_id')

        deleted, _ = Like.objects.filter(
            user=request.user,
            post_id=post_id
        ).delete()

        if deleted:
            return Response({"message": "Unliked"}, status=200)

        return Response({"error": "You haven't liked this post"}, status=400)


class CommentPostView(generics.CreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
from django.db.models import Count
from rest_framework import generics, permissions
from .models import Post
from .serializers import PostSerializer
from accounts.models import Follow

class ExploreView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Get users you follow
        following_ids = Follow.objects.filter(
            follower=self.request.user
        ).values_list('following_id', flat=True)

        # Explore = posts NOT from people you follow
        return (
            Post.objects.exclude(user_id__in=following_ids)
            .annotate(like_count=Count('like'))
            .order_by('-like_count', '-created_at')[:50]
        )
from rest_framework import generics, permissions
from rest_framework.response import Response
from django.contrib.auth.models import User
from .models import Thread, Message
from .serializers import ThreadSerializer, MessageSerializer

class ThreadListView(generics.ListAPIView):
    serializer_class = ThreadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Thread.objects.filter(users=self.request.user).order_by('-updated_at')


class ThreadDetailView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        thread_id = self.kwargs['thread_id']
        return Message.objects.filter(thread_id=thread_id).order_by('created_at')


class SendMessageView(generics.CreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        thread_id = self.kwargs['thread_id']
        serializer.save(sender=self.request.user, thread_id=thread_id)
        Thread.objects.filter(id=thread_id).update(updated_at=serializer.instance.created_at)


class StartThreadView(generics.CreateAPIView):
    serializer_class = ThreadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        other_user_id = kwargs.get('user_id')
        other_user = User.objects.get(id=other_user_id)

        # Check if thread already exists
        thread = Thread.objects.filter(users=request.user).filter(users=other_user).first()

        if thread:
            return Response({"thread_id": thread.id})

        # Create new thread
        thread = Thread.objects.create()
        thread.users.add(request.user, other_user)
        return Response({"thread_id": thread.id})
from rest_framework import generics, permissions
from rest_framework.response import Response
from django.contrib.auth.models import User
from posts.models import Post
from accounts.serializers import ProfileSerializer
from posts.serializers import PostSerializer

class SearchView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        query = request.GET.get('q', '')

        users = User.objects.filter(username__icontains=query)[:20]
        posts = Post.objects.filter(caption__icontains=query)[:20]

        return Response({
            "users": ProfileSerializer([u.profile for u in users], many=True).data,
            "posts": PostSerializer(posts, many=True).data
        })
from rest_framework import generics, permissions
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from accounts.models import Follow
from .models import Story
from .serializers import StorySerializer

class CreateStoryView(generics.CreateAPIView):
    serializer_class = StorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class StoryFeedView(generics.ListAPIView):
    serializer_class = StorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        following_ids = Follow.objects.filter(
            follower=self.request.user
        ).values_list('following_id', flat=True)

        return Story.objects.filter(
            user_id__in=list(following_ids) + [self.request.user.id],
            created_at__gte=timezone.now() - timedelta(hours=24)
        ).order_by('-created_at')
