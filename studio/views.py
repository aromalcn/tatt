from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DetailView,
    FormView,
    ListView,
    TemplateView,
    UpdateView,
    DeleteView,
)

from .forms import (
    AnnouncementForm,
    ArtworkForm,
    BookingForm,
    FlashDesignForm,
    GratitudeGiftForm,
    MemoryShelfItemForm,
    SignupForm,
)
from .models import (
    Announcement,
    ArtistProfile,
    Artwork,
    Booking,
    FlashDesign,
    GratitudeGift,
    MemoryShelfItem,
    Service,
    TattooStyle,
    User,
)


def home(request):
    announcements = [a for a in Announcement.objects.all() if a.is_active()]
    flash_designs = FlashDesign.objects.filter(is_sold=False).select_related("artist")[:6]
    artists = ArtistProfile.objects.select_related("user").prefetch_related("styles")[:6]
    services = Service.objects.all()[:6]
    return render(
        request,
        "home.html",
        {
            "announcements": announcements,
            "flash_designs": flash_designs,
            "artists": artists,
            "services": services,
        },
    )


class ArtistListView(ListView):
    model = ArtistProfile
    template_name = "artists_list.html"
    context_object_name = "artists"


class ArtistDetailView(DetailView):
    model = ArtistProfile
    template_name = "artist_detail.html"
    context_object_name = "artist"

    def get_queryset(self):
        return (
            ArtistProfile.objects.select_related("user")
            .prefetch_related("styles", "artworks")
        )


class TattooStyleListView(ListView):
    model = TattooStyle
    template_name = "styles_list.html"
    context_object_name = "styles"


class ArtworkListView(ListView):
    model = Artwork
    template_name = "gallery.html"
    context_object_name = "artworks"
    paginate_by = 20

    def get_queryset(self):
        queryset = (
            Artwork.objects.select_related("artist", "artist__user", "style")
            .order_by("-created_at")
        )
        style_id = self.request.GET.get("style")
        artist_id = self.request.GET.get("artist")
        if style_id:
            queryset = queryset.filter(style_id=style_id)
        if artist_id:
            queryset = queryset.filter(artist_id=artist_id)
        return queryset

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["styles"] = TattooStyle.objects.all()
        ctx["artists"] = ArtistProfile.objects.select_related("user")
        return ctx


class ServiceListView(ListView):
    model = Service
    template_name = "services.html"
    context_object_name = "services"

class RoleRequiredMixin(UserPassesTestMixin):
    required_role: str

    def test_func(self):
        user: User = self.request.user
        return user.is_authenticated and (
            user.role in {self.required_role, User.Role.ADMIN} or user.is_superuser
        )


class BookingCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.CLIENT
    model = Booking
    form_class = BookingForm
    template_name = "booking_form.html"
    success_url = reverse_lazy("home")

    def get_form(self, *args, **kwargs):
        form = super().get_form(*args, **kwargs)
        form.fields["artist"].queryset = ArtistProfile.objects.select_related("user")
        return form

    def form_valid(self, form):
        form.instance.client = self.request.user
        form.instance.guest_name = ""
        form.instance.guest_email = ""
        form.instance.guest_phone = ""
        return super().form_valid(form)



class FlashDesignListView(ListView):
    model = FlashDesign
    template_name = "flash_list.html"
    context_object_name = "flash_designs"

    def get_queryset(self):
        return (
            FlashDesign.objects.select_related("artist", "artist__user", "style")
            .order_by("is_sold", "-created_at")
        )

class FlashDesignCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.ARTIST
    model = FlashDesign
    form_class = FlashDesignForm
    template_name = "flash_form.html"
    success_url = reverse_lazy("flash-list")

    def form_valid(self, form):
        form.instance.artist = self.request.user.artist_profile
        return super().form_valid(form)


class MemoryShelfListView(ListView):
    model = MemoryShelfItem
    template_name = "memory_shelf.html"
    context_object_name = "items"

    def get_queryset(self):
        return MemoryShelfItem.objects.select_related("artist", "artist__user")


class MemoryShelfCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.ARTIST
    model = MemoryShelfItem
    form_class = MemoryShelfItemForm
    template_name = "memory_shelf_form.html"
    success_url = reverse_lazy("memory-shelf")

    def form_valid(self, form):
        form.instance.artist = self.request.user.artist_profile
        return super().form_valid(form)


class GratitudeWallListView(ListView):
    model = GratitudeGift
    template_name = "gratitude_wall.html"
    context_object_name = "gifts"

    def get_queryset(self):
        return GratitudeGift.objects.filter(approved=True).select_related("client")


class GratitudeGiftCreateView(LoginRequiredMixin, CreateView):
    model = GratitudeGift
    form_class = GratitudeGiftForm
    template_name = "gratitude_form.html"
    success_url = reverse_lazy("gratitude-wall")

    def form_valid(self, form):
        form.instance.client = self.request.user
        return super().form_valid(form)


class AnnouncementListView(ListView):
    model = Announcement
    template_name = "announcements.html"
    context_object_name = "announcements"


class AnnouncementCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.ARTIST
    model = Announcement
    form_class = AnnouncementForm
    template_name = "announcement_form.html"
    success_url = reverse_lazy("announcements")

    def form_valid(self, form):
        form.instance.author = self.request.user.artist_profile
        messages.success(self.request, "Announcement posted successfully.")
        return super().form_valid(form)


class AnnouncementUpdateView(LoginRequiredMixin, RoleRequiredMixin, UpdateView):
    required_role = User.Role.ARTIST
    model = Announcement
    form_class = AnnouncementForm
    template_name = "announcement_form.html"
    success_url = reverse_lazy("announcements")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.role == User.Role.ADMIN:
            return qs
        return qs.filter(author__user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Announcement updated successfully.")
        return super().form_valid(form)


class AnnouncementDeleteView(LoginRequiredMixin, RoleRequiredMixin, DeleteView):
    required_role = User.Role.ARTIST
    model = Announcement
    success_url = reverse_lazy("announcements")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.role == User.Role.ADMIN:
            return qs
        return qs.filter(author__user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Announcement deleted successfully.")
        return super().delete(request, *args, **kwargs)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx["bookings"] = Booking.objects.filter(client=user)
        if user.is_authenticated and user.role == User.Role.ARTIST and hasattr(user, 'artist_profile'):
            ctx["artist_bookings"] = Booking.objects.filter(artist=user.artist_profile)
            ctx["flash_designs"] = FlashDesign.objects.filter(artist=user.artist_profile)
            ctx["artist_artworks"] = Artwork.objects.filter(artist=user.artist_profile)
        return ctx


class SignupView(FormView):
    template_name = "registration/signup.html"
    form_class = SignupForm
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        user = form.save()
        messages.success(self.request, "Account created. You can now log in.")
        return redirect("login")


class ArtistLoginView(LoginView):
    template_name = "registration/login.html"
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        user = form.get_user()
        if user.role not in [User.Role.ARTIST, User.Role.ADMIN]:
            messages.error(self.request, "Access denied. Artist or Admin only.")
            return redirect("artist-login")
        return super().form_valid(form)

    def get_success_url(self):
        return self.success_url


@login_required
def update_booking_status(request, pk, status):
    booking = get_object_or_404(Booking, pk=pk)
    # Only the artist of the booking or an admin can update status
    if request.user.role == User.Role.ARTIST and booking.artist.user == request.user or request.user.is_superuser:
        if status in [Booking.Status.APPROVED, Booking.Status.REJECTED]:
            booking.status = status
            booking.save()
            messages.success(request, f"Booking {status} successfully.")
    else:
        messages.error(request, "You do not have permission to perform this action.")
    
    return redirect("dashboard")


class FlashDesignUpdateView(LoginRequiredMixin, RoleRequiredMixin, UpdateView):
    required_role = User.Role.ARTIST
    model = FlashDesign
    form_class = FlashDesignForm
    template_name = "flash_form.html"
    success_url = reverse_lazy("dashboard")

    def get_queryset(self):
        # Only allow artists to edit their own flash designs
        return super().get_queryset().filter(artist__user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Flash design updated successfully.")
        return super().form_valid(form)


class ArtworkCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.ARTIST
    model = Artwork
    form_class = ArtworkForm
    template_name = "artwork_form.html"
    success_url = reverse_lazy("gallery")

    def form_valid(self, form):
        form.instance.artist = self.request.user.artist_profile
        messages.success(self.request, "Artwork added to the gallery.")
        return super().form_valid(form)


class ArtworkUpdateView(LoginRequiredMixin, RoleRequiredMixin, UpdateView):
    required_role = User.Role.ARTIST
    model = Artwork
    form_class = ArtworkForm
    template_name = "artwork_form.html"
    success_url = reverse_lazy("gallery")

    def get_queryset(self):
        # Only allow artists to edit their own artworks, but allow admins to edit all
        qs = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.role == User.Role.ADMIN:
            return qs
        return qs.filter(artist__user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Artwork updated successfully.")
        return super().form_valid(form)


class ArtworkDeleteView(LoginRequiredMixin, RoleRequiredMixin, DeleteView):
    required_role = User.Role.ARTIST
    model = Artwork
    success_url = reverse_lazy("gallery")

    def get_queryset(self):
        # Only allow artists to delete their own artworks, but allow admins to delete all
        qs = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.role == User.Role.ADMIN:
            return qs
        return qs.filter(artist__user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Artwork deleted successfully.")
        return super().delete(request, *args, **kwargs)
