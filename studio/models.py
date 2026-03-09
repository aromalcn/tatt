from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator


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
    profile_picture = models.ImageField(upload_to="artist_profiles/", null=True, blank=True)
    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    instagram_handle = models.CharField(max_length=100, blank=True)
    availability_notes = models.TextField(blank=True)
    styles = models.ManyToManyField(TattooStyle, related_name="artists", blank=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ["user__username"]

    def __str__(self) -> str:
        return f"Artist: {self.user.get_full_name() or self.user.username}"


class Service(models.Model):
    class Type(models.TextChoices):
        TATTOO = "tattoo", "Tattoo"
        PIERCING = "piercing", "Piercing"

    name = models.CharField(max_length=120)
    service_type = models.CharField(
        max_length=20, choices=Type.choices, default=Type.TATTOO
    )
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=8, decimal_places=2, help_text="Base price or fixed price for piercings."
    )
    duration_minutes = models.PositiveIntegerField(default=60)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class PiercingOption(models.Model):
    class Tier(models.TextChoices):
        BASIC = "basic", "Basic"
        ADVANCED = "advanced", "Advanced"

    name = models.CharField(max_length=100, unique=True)
    tier = models.CharField(max_length=20, choices=Tier.choices, default=Tier.BASIC)
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        help_text="Fixed price for this piercing type."
    )

    class Meta:
        ordering = ["tier", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_tier_display()}) - ₹{self.price}"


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
        PENDING_ALLOTMENT = "pending_allotment", "Awaiting Artist Allotment"
        AWAITING_PRICE = "awaiting_price", "Awaiting Artist Price"
        AWAITING_VERIFICATION = "awaiting_verification", "Awaiting Admin Verification"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        COMPLETED = "completed", "Completed"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    # Admin allots this
    artist = models.ForeignKey(
        ArtistProfile, 
        on_delete=models.CASCADE, 
        related_name="bookings",
        null=True,
        blank=True
    )
    # User preference
    preferred_artist = models.ForeignKey(
        ArtistProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="preferred_bookings"
    )
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="bookings")
    scheduled_for = models.DateTimeField()
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.PENDING_ALLOTMENT
    )
    
    # Tattoo specific details
    price_range = models.CharField(max_length=100, blank=True, help_text="Expected budget range for the tattoo.")
    placement = models.CharField(max_length=200, blank=True, help_text="Preferred location on the body (e.g. forearm, upper back).")
    tattoo_description = models.TextField(blank=True, help_text="Detailed description of the design, theme, and specific elements you want to include.")
    reference_photos = models.ImageField(upload_to="booking_references/", blank=True, null=True, help_text="Upload any reference images for the design or placement.")

    # Piercing specific details
    piercing_tier = models.CharField(
        max_length=20, choices=PiercingOption.Tier.choices, blank=True,
        help_text="Basic piercings are simpler and less painful. Advanced piercings are more complex and require more aftercare."
    )
    piercing_option = models.ForeignKey(
        PiercingOption, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name="Piercing Type",
        help_text="Specific piercing selected (e.g. Helix, Septum)."
    )
    piercing_type = models.CharField(max_length=100, blank=True, help_text="Specific piercing selected (Legacy text field).")
    # piercing_price_range removed as per user request
    
    # Financials
    advance_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True, 
        validators=[MinValueValidator(0)],
        help_text="Optional advance amount paid during booking."
    )
    is_advance_paid = models.BooleanField(default=False)
    proposed_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        validators=[MinValueValidator(0)]
    )
    is_price_verified = models.BooleanField(default=False)
    final_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        validators=[MinValueValidator(0)]
    )

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.service.name} with {self.artist} for {self.client.username} on {self.scheduled_for:%Y-%m-%d}"

    @property
    def is_piercing(self) -> bool:
        """True if this booking is for a piercing service.
        Checks both the service_type field and the service name for robustness."""
        return (
            self.service.service_type == Service.Type.PIERCING
            or "piercing" in self.service.name.lower()
        )

    @property
    def is_tattoo(self) -> bool:
        return not self.is_piercing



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


class ProductCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Product Categories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT, related_name="products")
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="products/", null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="orders")
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Order #{self.id} - {self.product.name} by {self.client.username}"
