from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Announcement, Artwork, Booking, FlashDesign, GratitudeGift, MemoryShelfItem, User


class BookingForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="Select your preferred date and time.",
    )

    class Meta:
        model = Booking
        fields = ["artist", "service", "scheduled_for", "notes"]



class FlashDesignForm(forms.ModelForm):
    class Meta:
        model = FlashDesign
        fields = ["title", "description", "style", "price", "image", "is_sold"]


class MemoryShelfItemForm(forms.ModelForm):
    class Meta:
        model = MemoryShelfItem
        fields = ["title", "story", "image"]


class GratitudeGiftForm(forms.ModelForm):
    class Meta:
        model = GratitudeGift
        fields = ["title", "message", "image"]


class ArtworkForm(forms.ModelForm):
    class Meta:
        model = Artwork
        fields = ["title", "description", "style", "image"]


class AnnouncementForm(forms.ModelForm):
    starts_at = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="When the announcement becomes visible.",
    )
    ends_at = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="Leave blank for no expiry.",
    )

    class Meta:
        model = Announcement
        fields = ["title", "message", "starts_at", "ends_at"]


class SignupForm(UserCreationForm):
    role = forms.ChoiceField(choices=User.Role.choices, initial=User.Role.CLIENT)

    class Meta:
        model = User
        fields = ["username", "email", "role", "password1", "password2"]

    def save(self, commit: bool = True):
        user = super().save(commit=False)
        user.role = self.cleaned_data["role"]
        user.email = self.cleaned_data.get("email", "")
        if commit:
            user.save()
        return user


