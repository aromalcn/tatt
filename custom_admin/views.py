from django.contrib.auth.views import LoginView
from django.contrib.auth import logout
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.views.decorators.http import require_POST
from django.contrib import messages
from studio.models import Booking, ArtistProfile, Artwork, User, Announcement, Service, TattooStyle, ProductCategory, Product, Order, PiercingOption

class SuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_superuser

@user_passes_test(lambda u: u.is_superuser)
def verify_artist(request, pk):
    artist = get_object_or_404(ArtistProfile, pk=pk)
    artist.is_verified = True
    artist.save()
    return redirect('custom_admin:artists')

class AdminLoginView(LoginView):
    template_name = 'custom_admin/login.html'
    
    def get_success_url(self):
        return reverse_lazy('custom_admin:dashboard')

class AdminDashboardView(LoginRequiredMixin, SuperuserRequiredMixin, TemplateView):
    template_name = 'custom_admin/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_bookings'] = Booking.objects.count()
        context['pending_bookings'] = Booking.objects.filter(
            status__in=[Booking.Status.PENDING_ALLOTMENT, Booking.Status.AWAITING_VERIFICATION]
        ).count()
        context['total_artists'] = ArtistProfile.objects.count()
        context['total_artworks'] = Artwork.objects.count()
        context['recent_bookings'] = Booking.objects.select_related('client', 'artist__user', 'service').order_by('-created_at')[:5]
        return context

class AdminArtistListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = ArtistProfile
    template_name = 'custom_admin/artists.html'
    context_object_name = 'artists'

class AdminBookingListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = Booking
    template_name = 'custom_admin/bookings.html'
    context_object_name = 'bookings'
    ordering = '-created_at'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['artists'] = ArtistProfile.objects.filter(is_verified=True).select_related('user')
        return ctx

@require_POST
@user_passes_test(lambda u: u.is_superuser)
def allot_artist(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    artist_id = request.POST.get('artist_id')
    artist = get_object_or_404(ArtistProfile, pk=artist_id)
    booking.artist = artist
    
    if booking.service.service_type == Service.Type.TATTOO:
        booking.status = Booking.Status.AWAITING_PRICE
    else:
        booking.status = Booking.Status.APPROVED
        # Set the fixed price for piercings
        if booking.piercing_option:
            booking.proposed_price = booking.piercing_option.price
            booking.final_price = booking.piercing_option.price
            booking.is_price_verified = True
    
    booking.save()
    messages.success(request, f"Artist {artist.user.username} allotted successfully.")
    return redirect('custom_admin:bookings')

@require_POST
@user_passes_test(lambda u: u.is_superuser)
def verify_price(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    action = request.POST.get('action')
    if action == 'verify':
        booking.is_price_verified = True
        booking.final_price = booking.proposed_price
        booking.status = Booking.Status.APPROVED
        booking.save()
        messages.success(request, "Price verified and booking approved.")
    else:
        # If rejected, maybe move it back to awaiting_price so artist can re-try
        booking.status = Booking.Status.AWAITING_PRICE
        booking.save()
        messages.warning(request, "Price rejected. Booking sent back to artist for re-pricing.")
    return redirect('custom_admin:bookings')

class AdminArtworkListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = Artwork
    template_name = 'custom_admin/gallery.html'
    context_object_name = 'artworks'
    ordering = '-created_at'

class AdminUserListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = User
    template_name = 'custom_admin/users.html'
    context_object_name = 'users'
    ordering = '-date_joined'

@require_POST
@user_passes_test(lambda u: u.is_superuser)
def reset_user_password(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    user_obj.set_password('defaultpass123')
    user_obj.save()
    messages.success(request, f"Password for {user_obj.username} has been reset to 'defaultpass123'.")
    return redirect('custom_admin:users')

@require_POST
@user_passes_test(lambda u: u.is_superuser)
def update_user_role(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    new_role = request.POST.get('role')
    if new_role in [choice[0] for choice in User.Role.choices]:
        user_obj.role = new_role
        user_obj.save()
        messages.success(request, f"Role for {user_obj.username} updated to {user_obj.get_role_display()}.")
    else:
        messages.error(request, "Invalid role selected.")
    return redirect('custom_admin:users')

class AdminAnnouncementListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = Announcement
    template_name = 'custom_admin/announcements.html'
    context_object_name = 'announcements'
    ordering = '-starts_at'

class AdminServiceListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = Service
    template_name = 'custom_admin/services.html'
    context_object_name = 'services'
    ordering = 'name'

def admin_logout(request):
    logout(request)
    return redirect('custom_admin:login')

class AdminStyleListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = TattooStyle
    template_name = 'custom_admin/styles.html'
    context_object_name = 'styles'
    ordering = 'name'

class AdminStyleCreateView(LoginRequiredMixin, SuperuserRequiredMixin, CreateView):
    model = TattooStyle
    fields = ['name', 'description', 'origin', 'meaning']
    template_name = 'custom_admin/style_form.html'
    success_url = reverse_lazy('custom_admin:styles')

    def form_valid(self, form):
        messages.success(self.request, f"Style '{form.instance.name}' added successfully.")
        return super().form_valid(form)

class AdminStyleUpdateView(LoginRequiredMixin, SuperuserRequiredMixin, UpdateView):
    model = TattooStyle
    fields = ['name', 'description', 'origin', 'meaning']
    template_name = 'custom_admin/style_form.html'
    success_url = reverse_lazy('custom_admin:styles')

    def form_valid(self, form):
        messages.success(self.request, f"Style '{form.instance.name}' updated successfully.")
        return super().form_valid(form)

class AdminStyleDeleteView(LoginRequiredMixin, SuperuserRequiredMixin, DeleteView):
    model = TattooStyle
    template_name = 'custom_admin/style_confirm_delete.html'
    success_url = reverse_lazy('custom_admin:styles')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Style deleted successfully.")
        return super().delete(request, *args, **kwargs)

class AdminArtworkCreateView(LoginRequiredMixin, SuperuserRequiredMixin, CreateView):
    model = Artwork
    fields = ['artist', 'title', 'description', 'style', 'image']
    template_name = 'custom_admin/gallery_form.html'
    success_url = reverse_lazy('custom_admin:gallery')

    def form_valid(self, form):
        messages.success(self.request, f"Artwork '{form.instance.title}' added successfully.")
        return super().form_valid(form)

class AdminArtworkUpdateView(LoginRequiredMixin, SuperuserRequiredMixin, UpdateView):
    model = Artwork
    fields = ['artist', 'title', 'description', 'style', 'image']
    template_name = 'custom_admin/gallery_form.html'
    success_url = reverse_lazy('custom_admin:gallery')

    def form_valid(self, form):
        messages.success(self.request, f"Artwork '{form.instance.title}' updated successfully.")
        return super().form_valid(form)

class AdminArtworkDeleteView(LoginRequiredMixin, SuperuserRequiredMixin, DeleteView):
    model = Artwork
    template_name = 'custom_admin/gallery_confirm_delete.html'
    success_url = reverse_lazy('custom_admin:gallery')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Artwork deleted successfully.")
        return super().delete(request, *args, **kwargs)

class AdminAnnouncementCreateView(LoginRequiredMixin, SuperuserRequiredMixin, CreateView):
    model = Announcement
    fields = ['author', 'title', 'message', 'starts_at', 'ends_at']
    template_name = 'custom_admin/announcement_form.html'
    success_url = reverse_lazy('custom_admin:announcements')

    def form_valid(self, form):
        messages.success(self.request, f"Announcement '{form.instance.title}' added successfully.")
        return super().form_valid(form)

class AdminAnnouncementUpdateView(LoginRequiredMixin, SuperuserRequiredMixin, UpdateView):
    model = Announcement
    fields = ['author', 'title', 'message', 'starts_at', 'ends_at']
    template_name = 'custom_admin/announcement_form.html'
    success_url = reverse_lazy('custom_admin:announcements')

    def form_valid(self, form):
        messages.success(self.request, f"Announcement '{form.instance.title}' updated successfully.")
        return super().form_valid(form)

class AdminAnnouncementDeleteView(LoginRequiredMixin, SuperuserRequiredMixin, DeleteView):
    model = Announcement
    template_name = 'custom_admin/announcement_confirm_delete.html'
    success_url = reverse_lazy('custom_admin:announcements')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Announcement deleted successfully.")
        return super().delete(request, *args, **kwargs)

class AdminProductListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = Product
    template_name = 'custom_admin/products.html'
    context_object_name = 'products'
    ordering = '-created_at'

class AdminProductCreateView(LoginRequiredMixin, SuperuserRequiredMixin, CreateView):
    model = Product
    fields = ['name', 'category', 'description', 'price', 'stock_quantity', 'image', 'is_active']
    template_name = 'custom_admin/product_form.html'
    success_url = reverse_lazy('custom_admin:products')

    def form_valid(self, form):
        messages.success(self.request, f"Product '{form.instance.name}' added successfully.")
        return super().form_valid(form)

class AdminProductUpdateView(LoginRequiredMixin, SuperuserRequiredMixin, UpdateView):
    model = Product
    fields = ['name', 'category', 'description', 'price', 'stock_quantity', 'image', 'is_active']
    template_name = 'custom_admin/product_form.html'
    success_url = reverse_lazy('custom_admin:products')

    def form_valid(self, form):
        messages.success(self.request, f"Product '{form.instance.name}' updated successfully.")
        return super().form_valid(form)

class AdminProductDeleteView(LoginRequiredMixin, SuperuserRequiredMixin, DeleteView):
    model = Product
    template_name = 'custom_admin/product_confirm_delete.html'
    success_url = reverse_lazy('custom_admin:products')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Product deleted successfully.")
        return super().delete(request, *args, **kwargs)

class AdminOrderListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = Order
    template_name = 'custom_admin/orders.html'
    context_object_name = 'orders'
    ordering = '-created_at'

# Piercing Options CRUD
class AdminPiercingOptionListView(LoginRequiredMixin, SuperuserRequiredMixin, ListView):
    model = PiercingOption
    template_name = 'custom_admin/piercing_options.html'
    context_object_name = 'options'
    ordering = ['tier', 'name']

class AdminPiercingOptionCreateView(LoginRequiredMixin, SuperuserRequiredMixin, CreateView):
    model = PiercingOption
    fields = ['name', 'tier', 'price']
    template_name = 'custom_admin/piercing_option_form.html'
    success_url = reverse_lazy('custom_admin:piercing-options')

    def form_valid(self, form):
        messages.success(self.request, f"Piercing option '{form.instance.name}' added successfully.")
        return super().form_valid(form)

class AdminPiercingOptionUpdateView(LoginRequiredMixin, SuperuserRequiredMixin, UpdateView):
    model = PiercingOption
    fields = ['name', 'tier', 'price']
    template_name = 'custom_admin/piercing_option_form.html'
    success_url = reverse_lazy('custom_admin:piercing-options')

    def form_valid(self, form):
        messages.success(self.request, f"Piercing option '{form.instance.name}' updated successfully.")
        return super().form_valid(form)

class AdminPiercingOptionDeleteView(LoginRequiredMixin, SuperuserRequiredMixin, DeleteView):
    model = PiercingOption
    template_name = 'custom_admin/piercing_option_confirm_delete.html'
    success_url = reverse_lazy('custom_admin:piercing-options')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Piercing option deleted successfully.")
        return super().delete(request, *args, **kwargs)
