from django.db import models

class Pet(models.Model):
    pet_id = models.AutoField(primary_key=True)

    # Owner / Reporter details
    owner_name = models.CharField(max_length=255)
    owner_contact = models.CharField(max_length=20)

    reporter_email = models.CharField(max_length=255, blank=True)
    reporter_id = models.IntegerField(null=True)

    # Pet details
    pet_name = models.CharField(max_length=255, null=True, blank=True)
    pet_type = models.CharField(max_length=50)  # Dog, Cat, Bird, etc.
    breed = models.CharField(max_length=255, null=True, blank=True)
    color = models.CharField(max_length=255)
    gender = models.CharField(
        max_length=10,
        choices=[("male", "Male"), ("female", "Female")]
    )

    # Case details
    status = models.CharField(
        max_length=20,
        choices=[
            ("lost", "Lost"),
            ("found", "Found"),
            ("reunited", "Reunited"),
            ("closed", "Closed"),
        ],
        default="lost"
    )

    location = models.CharField(max_length=255)
    date_occurred = models.DateField()
    description = models.TextField()

    # Image (single image for Milestone 2)
    image = models.ImageField(upload_to="pet_images/", null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.pet_type} - {self.status} - {self.location}"
    

class Notification(models.Model):
    notification_id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message

