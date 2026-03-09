from django.urls import path
from . import views

app_name = 'custom_admin'

urlpatterns = [
    path('', views.AdminDashboardView.as_view(), name='dashboard'),
    path('users/', views.AdminUserListView.as_view(), name='users'),
    path('users/<int:pk>/reset-password/', views.reset_user_password, name='reset_user_password'),
    path('users/<int:pk>/update-role/', views.update_user_role, name='update_user_role'),
    path('artists/', views.AdminArtistListView.as_view(), name='artists'),
    path('bookings/', views.AdminBookingListView.as_view(), name='bookings'),
    path('bookings/<int:pk>/allot/', views.allot_artist, name='allot_artist'),
    path('bookings/<int:pk>/verify-price/', views.verify_price, name='verify_price'),
    path('gallery/', views.AdminArtworkListView.as_view(), name='gallery'),
    path('gallery/add/', views.AdminArtworkCreateView.as_view(), name='gallery_add'),
    path('gallery/<int:pk>/edit/', views.AdminArtworkUpdateView.as_view(), name='gallery_edit'),
    path('gallery/<int:pk>/delete/', views.AdminArtworkDeleteView.as_view(), name='gallery_delete'),
    path('announcements/', views.AdminAnnouncementListView.as_view(), name='announcements'),
    path('announcements/add/', views.AdminAnnouncementCreateView.as_view(), name='announcement_add'),
    path('announcements/<int:pk>/edit/', views.AdminAnnouncementUpdateView.as_view(), name='announcement_edit'),
    path('announcements/<int:pk>/delete/', views.AdminAnnouncementDeleteView.as_view(), name='announcement_delete'),
    path('services/', views.AdminServiceListView.as_view(), name='services'),
    path('styles/', views.AdminStyleListView.as_view(), name='styles'),
    path('styles/add/', views.AdminStyleCreateView.as_view(), name='style_add'),
    path('styles/<int:pk>/edit/', views.AdminStyleUpdateView.as_view(), name='style_edit'),
    path('styles/<int:pk>/delete/', views.AdminStyleDeleteView.as_view(), name='style_delete'),
    path('products/', views.AdminProductListView.as_view(), name='products'),
    path('products/add/', views.AdminProductCreateView.as_view(), name='product_add'),
    path('products/<int:pk>/edit/', views.AdminProductUpdateView.as_view(), name='product_edit'),
    path('products/<int:pk>/delete/', views.AdminProductDeleteView.as_view(), name='product-delete'),
    path('orders/', views.AdminOrderListView.as_view(), name='orders'),
    
    # Piercing Options
    path('piercing-options/', views.AdminPiercingOptionListView.as_view(), name='piercing-options'),
    path('piercing-options/add/', views.AdminPiercingOptionCreateView.as_view(), name='piercing-option-add'),
    path('piercing-options/<int:pk>/edit/', views.AdminPiercingOptionUpdateView.as_view(), name='piercing-option-edit'),
    path('piercing-options/<int:pk>/delete/', views.AdminPiercingOptionDeleteView.as_view(), name='piercing-option-delete'),
    path('artists/<int:pk>/verify/', views.verify_artist, name='verify_artist'),
    path('login/', views.AdminLoginView.as_view(), name='login'),
    path('logout/', views.admin_logout, name='logout'),
]
