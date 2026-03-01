from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENT = "client", "Client"
        ARTIST = "artist", "Artist"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CLIENT)

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=30, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    def __str__(self) -> str:
        return f"Profile for {self.user.username}"


class TattooStyle(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    origin = models.CharField(max_length=150, blank=True)
    meaning = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ArtistProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="artist_profile"
    )
    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    instagram_handle = models.CharField(max_length=100, blank=True)
    availability_notes = models.TextField(blank=True)
    styles = models.ManyToManyField(TattooStyle, related_name="artists", blank=True)

    class Meta:
        ordering = ["user__username"]

    def __str__(self) -> str:
        return f"Artist: {self.user.get_full_name() or self.user.username}"


class Service(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration_minutes = models.PositiveIntegerField(default=60)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Artwork(models.Model):
    artist = models.ForeignKey(
        ArtistProfile, on_delete=models.CASCADE, related_name="artworks"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    style = models.ForeignKey(
        TattooStyle, on_delete=models.SET_NULL, null=True, blank=True, related_name="artworks"
    )
    image = models.ImageField(upload_to="artworks/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    artist = models.ForeignKey(
        ArtistProfile, on_delete=models.CASCADE, related_name="bookings"
    )
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="bookings")
    scheduled_for = models.DateTimeField()
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.service.name} with {self.artist} for {self.client.username} on {self.scheduled_for:%Y-%m-%d}"



class Announcement(models.Model):
    author = models.ForeignKey(
        ArtistProfile, on_delete=models.CASCADE, related_name="announcements", null=True, blank=True
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    starts_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-starts_at"]

    def is_active(self) -> bool:
        if self.ends_at:
            return self.starts_at <= timezone.now() <= self.ends_at
        return self.starts_at <= timezone.now()

    def __str__(self) -> str:
        return self.title


class FlashDesign(models.Model):
    artist = models.ForeignKey(
        ArtistProfile, on_delete=models.CASCADE, related_name="flash_designs"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    style = models.ForeignKey(
        TattooStyle, on_delete=models.SET_NULL, null=True, blank=True, related_name="flash_designs"
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    is_sold = models.BooleanField(default=False)
    image = models.ImageField(upload_to="flash/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_sold", "-created_at"]

    def __str__(self) -> str:
        return self.title


class MemoryShelfItem(models.Model):
    artist = models.ForeignKey(
        ArtistProfile, on_delete=models.CASCADE, related_name="memory_items"
    )
    title = models.CharField(max_length=150)
    story = models.TextField()
    image = models.ImageField(upload_to="memory_shelf/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class GratitudeGift(models.Model):
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="gifts"
    )
    title = models.CharField(max_length=150)
    message = models.TextField(blank=True)
    image = models.ImageField(upload_to="gratitude/", null=True, blank=True)
    approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


