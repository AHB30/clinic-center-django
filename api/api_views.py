from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from rest_framework import status, permissions
from rest_framework.authtoken.models import Token
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

class LoginAPIView(APIView):
    """API view for user login with token generation."""

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        if not username or not password:
            return Response({"error": "Username and password required"}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=username, password=password)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({"token": token.key, "id": user.id, "username": user.username})
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


class RegisterAPIView(APIView):
    """API view for registering a new user."""

    def post(self, request):
        username = request.data.get("username")
        email = request.data.get("email")
        password = request.data.get("password")

        if not username or not email or not password:
            return Response({"error": "All fields are required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_email(email)
        except ValidationError:
            return Response({"error": "Invalid email"}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({"error": "Username taken"}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(email=email).exists():
            return Response({"error": "Email already registered"}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, email=email, password=password)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "id": user.id, "username": user.username}, status=status.HTTP_201_CREATED)


class UserListAPIView(APIView):
    """List all users for admin with pagination."""
    permission_classes = [permissions.IsAdminUser]
    page_size = 10

    def get(self, request):
        paginator = PageNumberPagination()
        paginator.page_size = self.page_size
        users = User.objects.all().values("id", "username", "email")
        result_page = paginator.paginate_queryset(users, request)
        return paginator.get_paginated_response(result_page)


class CustomTokenLogoutView(APIView):
    """Logout view for token-based authentication."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not request.auth:
            return Response({"error": "No token found"}, status=status.HTTP_400_BAD_REQUEST)
        request.auth.delete()
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class AuthUserAPIView(APIView):
    """Retrieve currently authenticated user's info."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({"id": user.id, "username": user.username, "email": user.email})