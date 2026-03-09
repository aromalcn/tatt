from django.utils import timezone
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
    ArtistProfileForm,
    ArtworkForm,
    BookingForm,
    FlashDesignForm,
    FinalPaymentUpdateForm,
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
    PiercingOption,
    Service,
    TattooStyle,
    User,
    ProductCategory,
    Product,
    Order,
)


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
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
        if not user.is_authenticated:
            return False
            
        if user.is_superuser or user.role == User.Role.ADMIN:
            return True
            
        if user.role == self.required_role:
            if user.role == User.Role.ARTIST:
                return getattr(user, 'artist_profile', None) and user.artist_profile.is_verified
            return True
        return False


class BookingCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.CLIENT
    model = Booking
    form_class = BookingForm
    template_name = "booking_form.html"
    success_url = reverse_lazy("dashboard")

    def get_form(self, *args, **kwargs):
        form = super().get_form(*args, **kwargs)
        return form

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["piercing_options"] = PiercingOption.objects.all()
        return ctx

    def form_valid(self, form):
        form.instance.client = self.request.user
        # For piercings, set the fixed price immediately
        if form.instance.is_piercing and form.instance.piercing_option:
            form.instance.proposed_price = form.instance.piercing_option.price
            form.instance.is_price_verified = True
        
        response = super().form_valid(form)
        advance_amount = self.object.advance_amount
        if advance_amount and advance_amount > 0:
            self.request.session['demo_pay_booking_id'] = self.object.id
            self.request.session['demo_pay_amount'] = str(advance_amount)
            return redirect('demo-payment')
        
        messages.success(self.request, "Your booking request has been submitted! An admin will review it and allot an artist shortly.")
        return response

class DemoPaymentView(LoginRequiredMixin, TemplateView):
    template_name = "demo_payment.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['amount'] = self.request.session.get('demo_pay_amount', 0)
        return ctx

@login_required
def demo_payment_process(request):
    if request.method == "POST":
        booking_id = request.session.get('demo_pay_booking_id')
        if booking_id:
            try:
                booking = Booking.objects.get(id=booking_id)
                booking.is_advance_paid = True
                booking.save()
                del request.session['demo_pay_booking_id']
                del request.session['demo_pay_amount']
                messages.success(request, "Advance payment successful! Your booking request has been submitted.")
            except Booking.DoesNotExist:
                messages.error(request, "Booking not found.")
        return redirect('dashboard')
    return redirect('demo-payment')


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


class GratitudeGiftCreateView(LoginRequiredMixin, RoleRequiredMixin, CreateView):
    required_role = User.Role.ARTIST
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

    def get(self, request, *args, **kwargs):
        user = self.request.user
        if user.is_authenticated and (user.is_superuser or user.role == User.Role.ADMIN):
            return redirect('custom_admin:dashboard')
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx["bookings"] = Booking.objects.filter(client=user).order_by("-updated_at")
        if user.is_authenticated and user.role == User.Role.ARTIST and hasattr(user, 'artist_profile'):
            # Artist sees bookings assigned to them
            ctx["artist_bookings"] = Booking.objects.filter(artist=user.artist_profile).order_by('status', '-scheduled_for')
            ctx["flash_designs"] = FlashDesign.objects.filter(artist=user.artist_profile)
            ctx["artist_artworks"] = Artwork.objects.filter(artist=user.artist_profile)
        return ctx

class ArtistCalendarView(LoginRequiredMixin, RoleRequiredMixin, TemplateView):
    required_role = User.Role.ARTIST
    template_name = "artist_calendar.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        artist = user.artist_profile
        # Only show approved bookings on calendar
        sessions = Booking.objects.filter(
            artist=artist, 
            status=Booking.Status.APPROVED
        ).order_by('scheduled_for')
        
        ctx["booked_sessions"] = sessions
        
        # Prepare sessions for JSON
        sessions_list = []
        for s in sessions:
            sessions_list.append({
                'id': s.id,
                'date': s.scheduled_for.strftime('%Y-%m-%d'),
                'title': s.service.name,
                'client': s.client.username,
                'time': s.scheduled_for.strftime('%H:%M'),
                'is_piercing': s.is_piercing,
                'price_range': s.price_range,
                'placement': s.placement,
                'description': s.tattoo_description,
                'reference_photos_url': s.reference_photos.url if getattr(s, 'reference_photos', None) else None,
                'piercing_tier': s.piercing_tier,
                'piercing_type': s.piercing_type,
                'piercing_price_range': s.piercing_price_range,
                'price': str(s.final_price) if s.final_price else "Not set",
                'notes': s.notes or "No additional notes"
            })
        ctx["booked_sessions_json"] = sessions_list
        return ctx


class ArtistPastSessionsView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    required_role = User.Role.ARTIST
    model = Booking
    template_name = "past_sessions.html"
    context_object_name = "past_sessions"

    def get_queryset(self):
        # Fetching sessions where status is APPROVED or COMPLETED and date is in the past
        return Booking.objects.filter(
            artist=self.request.user.artist_profile,
            status__in=[Booking.Status.APPROVED, Booking.Status.COMPLETED],
            scheduled_for__lt=timezone.now()
        ).order_by('-scheduled_for')

class ArtistUpdatePaymentView(LoginRequiredMixin, RoleRequiredMixin, UpdateView):
    required_role = User.Role.ARTIST
    model = Booking
    form_class = FinalPaymentUpdateForm
    template_name = "artist_update_payment.html"
    success_url = reverse_lazy("artist-past-sessions")

    def get_queryset(self):
        # Artist can only update their own bookings
        return Booking.objects.filter(artist=self.request.user.artist_profile)

    def form_valid(self, form):
        messages.success(self.request, "Final payment updated successfully.")
        return super().form_valid(form)


class SignupView(FormView):
    template_name = "registration/signup.html"
    form_class = SignupForm
    success_url = reverse_lazy("dashboard")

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
        user = self.request.user
        if user.is_authenticated and (user.is_superuser or user.role == User.Role.ADMIN):
            return reverse_lazy("custom_admin:dashboard")
        return self.success_url


@login_required
def update_booking_status(request, pk, status):
    booking = get_object_or_404(Booking, pk=pk)
    user = request.user
    
    # Check if user is the assigned artist OR a manager (Admin/Superuser)
    is_assigned_artist = (user.role == 'artist' and hasattr(user, 'artist_profile') and booking.artist == user.artist_profile)
    is_manager = user.is_superuser or user.role == 'admin'
    
    if is_assigned_artist or is_manager:
        if status.lower() == 'approved':
            booking.status = Booking.Status.APPROVED
            booking.save()
            messages.success(request, "Booking approved.")
        elif status.lower() == 'rejected':
            booking.status = Booking.Status.REJECTED
            booking.save()
            messages.success(request, "Booking rejected.")
        else:
            messages.error(request, f"Invalid status: {status}")
    else:
        messages.error(request, "You do not have permission to manage this booking.")
    
    referer = request.META.get('HTTP_REFERER')
    if referer and 'management' in referer:
        return redirect('custom_admin:bookings')
    return redirect('dashboard')

@login_required
def artist_propose_price(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if not hasattr(request.user, 'artist_profile') or booking.artist != request.user.artist_profile:
        messages.error(request, "Status update denied.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        price = request.POST.get('proposed_price')
        if price:
            try:
                price_val = float(price)
                if price_val < 0:
                    messages.error(request, "Price cannot be negative.")
                else:
                    booking.proposed_price = price_val
                    booking.status = Booking.Status.AWAITING_VERIFICATION
                    booking.save()
                    messages.success(request, f"Price of ${price_val:.2f} proposed for verification.")
            except ValueError:
                messages.error(request, "Please provide a valid numeric price.")
        else:
            messages.error(request, "Please provide a price.")
            
    return redirect('dashboard')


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


class ArtistProfileUpdateView(LoginRequiredMixin, RoleRequiredMixin, UpdateView):
    required_role = User.Role.ARTIST
    model = ArtistProfile
    form_class = ArtistProfileForm
    template_name = "artist_profile_form.html"
    
    def get_object(self, queryset=None):
        return self.request.user.artist_profile

    def get_success_url(self):
        return reverse_lazy("artist-detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully.")
        return super().form_valid(form)

class MarketplaceView(ListView):
    model = Product
    template_name = "marketplace/list.html"
    context_object_name = "products"
    
    def get_queryset(self):
        qs = Product.objects.filter(is_active=True).select_related('category')
        category_id = self.request.GET.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)
        return qs
        
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ProductCategory.objects.all()
        return ctx

class ProductDetailView(DetailView):
    model = Product
    template_name = "marketplace/detail.html"
    context_object_name = "product"

@login_required
def purchase_product(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    if request.method == "POST":
        quantity = int(request.POST.get('quantity', 1))
        
        if request.user.role != User.Role.CLIENT:
            messages.error(request, "Only clients can purchase products.")
            return redirect('marketplace_detail', pk=pk)
            
        if product.stock_quantity < quantity:
            messages.error(request, "Not enough stock available.")
            return redirect('marketplace_detail', pk=pk)
            
        total_price = product.price * quantity
        
        # Deduct stock
        product.stock_quantity -= quantity
        product.save()
        
        Order.objects.create(
            client=request.user,
            product=product,
            quantity=quantity,
            total_price=total_price,
            notes=request.POST.get('notes', '')
        )
        messages.success(request, f"Successfully placed an order for {quantity}x {product.name}!")
        return redirect('marketplace')
        
    return redirect('marketplace_detail', pk=pk)
