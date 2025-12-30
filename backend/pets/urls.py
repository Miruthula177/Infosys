from django.urls import path
from .views import (
    pet_list,
    pet_detail,
    create_pet_report,
    update_pet_report,
    delete_pet_report,
    admin_update_pet_status,
    admin_pet_list,
    admin_pet_stats,
    my_notifications,
)

urlpatterns = [
    # -------------------------
    # Public / User APIs
    # -------------------------
    path("", pet_list, name="pet-list"),
    path("create/", create_pet_report, name="pet-create"),
    path("<int:pet_id>/", pet_detail, name="pet-detail"),
    path("<int:pet_id>/update/", update_pet_report, name="pet-update"),
    path("<int:pet_id>/delete/", delete_pet_report, name="pet-delete"),

    # -------------------------
    # Admin APIs
    # -------------------------
    path("admin/pets/", admin_pet_list, name="admin-pet-list"),
    path("admin/stats/", admin_pet_stats, name="admin-pet-stats"),
    path(
        "<int:pet_id>/admin-update-status/",
        admin_update_pet_status,
        name="admin-update-pet-status"
    ),

    # -------------------------
    # Notifications
    # -------------------------
    path("notifications/", my_notifications, name="my-notifications"),
]
