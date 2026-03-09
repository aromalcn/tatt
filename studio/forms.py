from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Announcement, ArtistProfile, Artwork, Booking, FlashDesign, GratitudeGift, MemoryShelfItem, PiercingOption, User


class ArtistProfileForm(forms.ModelForm):
    class Meta:
        model = ArtistProfile
        fields = ["profile_picture", "bio", "experience_years", "instagram_handle", "availability_notes", "styles"]

class BookingForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="Select your preferred date and time.",
    )

    class Meta:
        model = Booking
        fields = [
            "preferred_artist", "service", "scheduled_for",
            # Tattoo fields
            "price_range", "placement", "tattoo_description", "reference_photos",
            # Piercing fields
            "piercing_tier", "piercing_option",
            # General
            "advance_amount",
            "notes",
        ]
        labels = {
            "preferred_artist": "Preferred Artist",
            "price_range": "Expected Price Range (Tattoo)",
            "placement": "Tattoo Placement",
            "tattoo_description": "Tattoo Description & Vision",
            "reference_photos": "Reference Photos",
            "piercing_tier": "Piercing Tier",
            "piercing_option": "Piercing Type",
            "advance_amount": "Optional Advance Amount (₹)",
        }
        widgets = {
            "price_range": forms.TextInput(attrs={"placeholder": "e.g. ₹2,000 - ₹8,000, or a maximum budget in ₹"}),
            "placement": forms.TextInput(attrs={"placeholder": "e.g. Forearm, Back, Leg, etc."}),
            "tattoo_description": forms.Textarea(attrs={"placeholder": "Describe your tattoo idea in detail. Mention style, theme, and specific elements to help the artist understand your vision.", "rows": 4}),
            "piercing_tier": forms.HiddenInput(),
            "piercing_option": forms.HiddenInput(),
            "advance_amount": forms.NumberInput(attrs={"placeholder": "e.g. 500", "min": "0", "step": "0.01"}),
            "notes": forms.Textarea(attrs={"placeholder": "Any other medical details or session preferences?", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["preferred_artist"].queryset = ArtistProfile.objects.select_related("user")
        self.fields["preferred_artist"].required = False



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
    class Meta:
        model = User
        fields = ["username", "email"]

    def save(self, commit: bool = True):
        user = super().save(commit=False)
        user.role = User.Role.CLIENT
        user.email = self.cleaned_data.get("email", "")
        if commit:
            user.save()
        return user


class FinalPaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["final_price"]
        labels = {
            "final_price": "Final Payment Amount (₹)"
        }
        widgets = {
            "final_price": forms.NumberInput(attrs={
                "class": "bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white w-full focus:border-ember/50 outline-none transition-all",
                "placeholder": "Enter final amount paid",
                "min": "0",
                "step": "0.01"
            })
        }
