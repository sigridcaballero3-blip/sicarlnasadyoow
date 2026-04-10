# API Documentation - Capstone Django Project

## Overview

The Capstone project provides both traditional Django views and can be extended with Django REST Framework for API endpoints. This document covers the current architecture and how to extend it.

## Current Implementation

The current project uses traditional Django views with session-based authentication. The REST Framework is already installed and configured but currently not used for API endpoints.

## URL Routing

### Authentication Endpoints

#### Home Page
```
GET /
```
Returns the home page with user statistics.

**Response**: HTML page with conditional content based on authentication status

---

#### User Registration
```
GET /register/
```
Returns the registration form page.

```
POST /register/
Content-Type: application/x-www-form-urlencoded

Parameters:
  username: string (required, max 150 chars)
  email: string (required, valid email)
  password1: string (required, min 8 chars)
  password2: string (required, must match password1)
  first_name: string (optional, max 30 chars)
  last_name: string (optional, max 150 chars)
```

**Success Response**: Redirects to home page with success message

**Error Response**: Returns registration form with error messages

---

#### User Login
```
GET /login/
```
Returns the login form page.

```
POST /login/
Content-Type: application/x-www-form-urlencoded

Parameters:
  username: string (required)
  password: string (required)
```

**Success Response**: Redirects to home page with success message

**Error Response**: Returns login form with error messages

---

#### User Logout
```
GET /logout/
```
Requires authentication.

**Response**: Redirects to home page with logout message

---

#### User Profile
```
GET /profile/
```
Requires authentication.

Returns the user profile page with editable form.

```
POST /profile/
Content-Type: application/x-www-form-urlencoded

Parameters:
  email: string (optional, valid email)
  first_name: string (optional, max 30 chars)
  last_name: string (optional, max 150 chars)
```

**Success Response**: Redirects to profile page with success message

**Error Response**: Returns profile form with error messages

---

#### View User Profile
```
GET /user/<username>/
```
Returns the public profile for the specified user.

**Parameters**: 
- `username`: The username of the user to view

**Response**: HTML page with user information

**Error**: 404 if user doesn't exist

---

## Creating REST API Endpoints

To extend this project with REST API endpoints, follow these steps:

### 1. Create Serializers

Create a new file `users/serializers.py`:

```python
from rest_framework import serializers
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']

class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined', 'last_login']
        read_only_fields = ['id', 'date_joined', 'last_login']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match'})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)
```

### 2. Create API Views

Create REST API views in `users/views.py`:

```python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User
from .serializers import UserSerializer, UserDetailSerializer, UserRegistrationSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]
    lookup_field = 'username'

    def get_serializer_class(self):
        if self.action == 'create':
            return UserRegistrationSerializer
        if self.action == 'retrieve':
            return UserDetailSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

### 3. Update URLs

Update `users/urls.py` to include API routes:

```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'api/users', views.UserViewSet, basename='user-api')

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.user_profile, name='profile'),
    path('user/<str:username>/', views.user_detail, name='user_detail'),
    path('', include(router.urls)),
]
```

### 4. Add Authentication

Add to Capstone/settings.py:

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
```

## API Response Format

### Successful Response (2xx)
```json
{
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_joined": "2026-03-25T10:30:00Z"
}
```

### Error Response (4xx, 5xx)
```json
{
    "detail": "Authentication credentials were not provided."
}
```

or

```json
{
    "username": ["This field must be unique."],
    "email": ["Enter a valid email address."]
}
```

## Authentication

### Session-Based (Current)
- Automatically set when user logs in
- Maintained via session cookies
- Suitable for web browsers and same-origin requests

### Token-Based (Recommended for APIs)

Install package:
```bash
pip install djangorestframework-simplejwt
```

To add JWT authentication for API routes:

```python
from rest_framework_simplejwt.tokens import RefreshToken

class TokenObtainView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
```

## Rate Limiting

Add to settings.py:

```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

## Filtering and Search

Add to views:

```python
from rest_framework import filters

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering_fields = ['username', 'date_joined']
    ordering = ['-date_joined']
```

## Pagination

Add to settings.py:

```python
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10
}
```

## Versioning

Add versioning support:

```python
REST_FRAMEWORK = {
    'DEFAULT_VERSIONING_CLASS': 'rest_framework.versioning.NamespaceVersioning',
}

# Update urls.py
urlpatterns = [
    path('api/v1/', include('users.urls')),
]
```

## Testing API Endpoints

Using curl:

```bash
# Register
curl -X POST http://localhost:8000/api/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepass123",
    "password2": "securepass123"
  }'

# Login and get session
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepass123"
  }'

# Fetch user profile
curl -X GET http://localhost:8000/api/users/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## CORS Configuration

Currently configured in settings.py:

```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:8000',
    'http://127.0.0.1:3000',
    'http://127.0.0.1:8000',
]
```

Adjust for your frontend URL in production.

---

For more information, see:
- Django REST Framework: https://www.django-rest-framework.org/
- Simple JWT: https://django-rest-framework-simplejwt.readthedocs.io/
