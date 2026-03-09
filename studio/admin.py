from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Announcement,
    ArtistProfile,
    Artwork,
    Booking,
    FlashDesign,
    GratitudeGift,
    MemoryShelfItem,
    PiercingOption,
    Service,
    TattooStyle,
    User,
    UserProfile,
)

# AUTH & CORE ------------------------------------------------------------------

# Basic User registration to prevent conflict
# admin.site.register(User)

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """
    Robust User Admin using standard ModelAdmin to avoid FieldSet errors
    with custom user models in this environment.
    """
    list_display = ("username", "email", "first_name", "last_name", "role", "is_staff")
    list_filter = ("role", "is_staff", "is_superuser")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("username",)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "avatar_thumbnail")
    search_fields = ("user__username", "user__email", "phone")
    autocomplete_fields = ["user"]

    @admin.display(description="Avatar")
    def avatar_thumbnail(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" style="height: 50px; border-radius: 50%;" />', obj.avatar.url)
        return "-"


# STUDIO MODELS ----------------------------------------------------------------

@admin.register(ArtistProfile)
class ArtistProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "experience_years", "instagram_handle", "get_styles")
    list_filter = ("styles", "experience_years")
    search_fields = ("user__username", "user__email", "instagram_handle")
    filter_horizontal = ("styles",)

    @admin.display(description="Styles")
    def get_styles(self, obj):
        return ", ".join([s.name for s in obj.styles.all()[:3]])


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("get_client_name", "service", "artist", "scheduled_for", "status")
    list_filter = ("status", "scheduled_for", "service", "artist")
    search_fields = ("guest_name", "guest_email", "client__username", "client__email")
    date_hierarchy = "scheduled_for"
    ordering = ("-scheduled_for",)

    @admin.display(description="Client")
    def get_client_name(self, obj):
        if obj.client:
            return obj.client.username
        return f"{obj.guest_name} (Guest)"


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_minutes")
    search_fields = ("name", "description")


@admin.register(PiercingOption)
class PiercingOptionAdmin(admin.ModelAdmin):
    list_display = ("name", "tier", "price")
    list_filter = ("tier",)
    search_fields = ("name",)


@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "style", "created_at", "thumbnail")
    list_filter = ("artist", "style", "created_at")
    search_fields = ("title", "description", "artist__user__username")
    readonly_fields = ("created_at",)

    @admin.display(description="Thumbnail")
    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height: 60px; border-radius: 4px;" />', obj.image.url)
        return "No Image"


@admin.register(FlashDesign)
class FlashDesignAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "price", "is_sold", "thumbnail")
    list_filter = ("is_sold", "artist", "style")
    search_fields = ("title", "description")
    readonly_fields = ("created_at",)

    @admin.display(description="Preview")
    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height: 60px; border-radius: 4px;" />', obj.image.url)
        return "-"


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "starts_at", "ends_at", "is_active")
    list_filter = ("starts_at", "ends_at")
    search_fields = ("title", "message")
    ordering = ("-starts_at",)


@admin.register(TattooStyle)
class TattooStyleAdmin(admin.ModelAdmin):
    list_display = ("name", "origin")
    search_fields = ("name", "description")


@admin.register(MemoryShelfItem)
class MemoryShelfItemAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "created_at")
    search_fields = ("title", "story")


@admin.register(GratitudeGift)
class GratitudeGiftAdmin(admin.ModelAdmin):
    list_display = ("title", "client", "approved", "created_at")
    list_filter = ("approved", "created_at")
    search_fields = ("title", "message", "client__username")
    actions = ["approve_gifts"]

    @admin.action(description="Approve selected gifts")
    def approve_gifts(self, request, queryset):
        queryset.update(approved=True)
