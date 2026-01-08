from django.shortcuts import render

# Create your views here.
from rest_framework.response import Response
from rest_framework import status

class FollowUserView(generics.CreateAPIView):
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        target_id = kwargs.get('user_id')
        if request.user.id == target_id:
            return Response({"error": "You cannot follow yourself"}, status=400)

        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following_id=target_id
        )

        if not created:
            return Response({"message": "Already following"}, status=200)

        return Response({"message": "Followed successfully"}, status=201)


class UnfollowUserView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, *args, **kwargs):
        target_id = kwargs.get('user_id')
        deleted, _ = Follow.objects.filter(
            follower=request.user,
            following_id=target_id
        ).delete()

        if deleted:
            return Response({"message": "Unfollowed successfully"}, status=200)
        return Response({"error": "You were not following this user"}, status=400)
