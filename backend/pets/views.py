from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework_simplejwt.backends import TokenBackend
from django.conf import settings

from .models import Pet, Notification
from .serializers import PetSerializer
from users.models import User


# =====================================================
# JWT USER EXTRACTION
# =====================================================
def get_user_from_token(request):
    auth = request.headers.get("Authorization")

    if not auth or not auth.startswith("Bearer "):
        return None

    token = auth.split(" ")[1]

    try:
        backend = TokenBackend(
            algorithm="HS256",
            signing_key=settings.SECRET_KEY
        )
        data = backend.decode(token, verify=True)
        user_id = data.get("user_id")
        return User.objects.get(user_id=user_id)
    except Exception:
        return None


def is_admin(user):
    return user and user.role == "admin"


# =====================================================
# USER / PUBLIC APIs
# =====================================================
@api_view(["GET"])
def pet_list(request):
    pets = Pet.objects.all().order_by("-created_at")
    serializer = PetSerializer(pets, many=True, context={"request": request})
    return Response(serializer.data)


@api_view(["GET"])
def pet_detail(request, pet_id):
    pet = get_object_or_404(Pet, pet_id=pet_id)
    serializer = PetSerializer(pet, context={"request": request})
    return Response(serializer.data)


@api_view(["POST"])
def create_pet_report(request):
    user = get_user_from_token(request)

    if not user:
        return Response(
            {"detail": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    data = request.data.copy()
    data["reporter_email"] = user.email
    data["reporter_id"] = user.user_id

    serializer = PetSerializer(data=data, context={"request": request})

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["PUT", "PATCH"])
def update_pet_report(request, pet_id):
    user = get_user_from_token(request)

    if not user:
        return Response(
            {"detail": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    pet = get_object_or_404(Pet, pet_id=pet_id)

    if pet.reporter_id != user.user_id:
        return Response(
            {"detail": "You are not allowed to edit this report."},
            status=status.HTTP_403_FORBIDDEN
        )

    data = request.data.copy()
    data["reporter_email"] = pet.reporter_email
    data["reporter_id"] = pet.reporter_id

    serializer = PetSerializer(
        pet, data=data, partial=True, context={"request": request}
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["DELETE"])
def delete_pet_report(request, pet_id):
    user = get_user_from_token(request)

    if not user:
        return Response(
            {"detail": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    pet = get_object_or_404(Pet, pet_id=pet_id)

    if pet.reporter_id != user.user_id:
        return Response(
            {"detail": "You are not allowed to delete this report."},
            status=status.HTTP_403_FORBIDDEN
        )

    pet.delete()
    return Response(
        {"message": "Report deleted successfully."},
        status=status.HTTP_204_NO_CONTENT
    )


# =====================================================
# ADMIN APIs
# =====================================================
@api_view(['GET'])
def admin_pet_list(request):
    user = get_user_from_token(request)

    if not is_admin(user):
        return Response(
            {"detail": "Admin access required."},
            status=status.HTTP_403_FORBIDDEN
        )

    status_filter = request.query_params.get("status")
    pets = Pet.objects.all().order_by("-created_at")

    if status_filter:
        pets = pets.filter(status=status_filter)

    serializer = PetSerializer(pets, many=True, context={"request": request})
    return Response(serializer.data)


@api_view(['GET'])
def admin_pet_stats(request):
    user = get_user_from_token(request)

    if not is_admin(user):
        return Response(
            {"detail": "Admin access required."},
            status=status.HTTP_403_FORBIDDEN
        )

    data = {
        "total": Pet.objects.count(),
        "lost": Pet.objects.filter(status="lost").count(),
        "found": Pet.objects.filter(status="found").count(),
        "reunited": Pet.objects.filter(status="reunited").count(),
        "closed": Pet.objects.filter(status="closed").count(),
    }

    return Response(data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
def admin_update_pet_status(request, pet_id):
    user = get_user_from_token(request)

    if not is_admin(user):
        return Response(
            {"detail": "Admin access required."},
            status=status.HTTP_403_FORBIDDEN
        )

    pet = get_object_or_404(Pet, pet_id=pet_id)

    new_status = request.data.get("status")
    if not new_status:
        return Response(
            {"detail": "Status field is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    old_status = pet.status
    pet.status = new_status
    pet.save()

    # 🔔 Notification
    Notification.objects.create(
        user_id=pet.reporter_id,
        message=f"Your pet report status changed from '{old_status}' to '{new_status}'."
    )

    serializer = PetSerializer(pet, context={"request": request})
    return Response(serializer.data, status=status.HTTP_200_OK)


# =====================================================
# USER NOTIFICATIONS
# =====================================================
@api_view(['GET'])
def my_notifications(request):
    user = get_user_from_token(request)

    if not user:
        return Response(
            {"detail": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    notifications = Notification.objects.filter(
        user_id=user.user_id
    ).order_by("-created_at")

    data = [
        {
            "notification_id": n.notification_id,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at,
        }
        for n in notifications
    ]

    return Response(data)
