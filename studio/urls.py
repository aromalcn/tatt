from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("artists/", views.ArtistListView.as_view(), name="artist-list"),
    path("artists/<int:pk>/", views.ArtistDetailView.as_view(), name="artist-detail"),
    path("styles/", views.TattooStyleListView.as_view(), name="style-list"),
    path("gallery/", views.ArtworkListView.as_view(), name="gallery"),
    path("services/", views.ServiceListView.as_view(), name="service-list"),
    path("book/", views.BookingCreateView.as_view(), name="booking-create"),
    path("flash/", views.FlashDesignListView.as_view(), name="flash-list"),
    path("flash/new/", views.FlashDesignCreateView.as_view(), name="flash-create"),
    path("memory-shelf/", views.MemoryShelfListView.as_view(), name="memory-shelf"),
    path(
        "memory-shelf/new/",
        views.MemoryShelfCreateView.as_view(),
        name="memory-shelf-create",
    ),
    path("gratitude/", views.GratitudeWallListView.as_view(), name="gratitude-wall"),
    path("gratitude/new/", views.GratitudeGiftCreateView.as_view(), name="gratitude-new"),
    path("announcements/", views.AnnouncementListView.as_view(), name="announcements"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("artist/login/", views.ArtistLoginView.as_view(), name="artist-login"),
    path("signup/", views.SignupView.as_view(), name="signup"),
    path("bookings/<int:pk>/status/<str:status>/", views.update_booking_status, name="update-booking-status"),
    path("flash/<int:pk>/edit/", views.FlashDesignUpdateView.as_view(), name="flash-edit"),
]



