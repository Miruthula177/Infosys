from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from .serializers import UserSerializer
from django.contrib.auth.hashers import check_password
from .models import User
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.backends import TokenBackend
from django.conf import settings

# ----------------------------------------
# USER REGISTRATION
# ----------------------------------------
@api_view(['POST'])
def register_user(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User registered successfully!"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ----------------------------------------
# NORMAL LOGIN
# ----------------------------------------
@api_view(['POST'])
def login_user(request):
    email = request.data.get('email')
    password = request.data.get('password')

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "Invalid email or password"}, status=400)

    if not check_password(password, user.password):
        return Response({"error": "Invalid email or password"}, status=400)

    return Response({
        "message": "Login successful",
        "user_id": user.user_id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    })


# ----------------------------------------
# JWT LOGIN
# ----------------------------------------
@api_view(['POST'])
def login_jwt(request):
    print("REQUEST DATA:", request.data)
    print("EMAIL:", request.data.get("email"))
    print("PASSWORD:", request.data.get("password"))

    email = request.data.get('email')
    password = request.data.get('password')

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "Invalid email or password"}, status=400)

    if not check_password(password, user.password):
        return Response({"error": "Invalid email or password"}, status=400)

    # Create JWT tokens
    refresh = RefreshToken.for_user(user)
    refresh['user_id'] = user.user_id   # store user id inside token

    return Response({
        "message": "Login successful",
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user_id": user.user_id,
        "email": user.email,
        "name": user.name,
        "role": user.role
    }, status=200)


# ----------------------------------------
# MANUAL TOKEN VERIFICATION (because custom User model)
# ----------------------------------------
def get_user_from_token(request):
    auth = request.headers.get("Authorization")

    if not auth or not auth.startswith("Bearer "):
        return None

    token = auth.split(" ")[1]

    try:
        backend = TokenBackend(algorithm="HS256", signing_key=settings.SECRET_KEY)
        data = backend.decode(token, verify=True)
        user_id = data.get("user_id")
        return User.objects.get(user_id=user_id)
    except Exception:
        return None


# ----------------------------------------
# PROTECTED VIEW (custom auth)
# ----------------------------------------
@api_view(['GET'])
def protected_view(request):
    user = get_user_from_token(request)

    if not user:
        return Response({"detail": "Invalid or missing token"}, status=401)

    return Response({
        "message": "You have access to this protected API!",
        "user": user.email
    })
