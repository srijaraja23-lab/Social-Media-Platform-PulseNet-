import os

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, Post, Profile

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


def _validate_image_file(file_obj):
    if not file_obj:
        return file_obj
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise forms.ValidationError(
            "Unsupported image format. Allowed: JPG, PNG, GIF, WEBP."
        )
    if file_obj.size > MAX_IMAGE_SIZE:
        raise forms.ValidationError("Image file must be 5 MB or smaller.")
    return file_obj


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=60, required=True, label="First Name")
    last_name = forms.CharField(max_length=60, required=False, label="Last Name")

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "input")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["content", "image", "image_url"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "composer-input",
                    "rows": 3,
                    "placeholder": "Share an update, project win, or thought...",
                }
            ),
            "image": forms.ClearableFileInput(
                attrs={"class": "file-input", "accept": "image/*"}
            ),
            "image_url": forms.URLInput(
                attrs={
                    "class": "input",
                    "placeholder": "Optional image URL (https://...)",
                }
            ),
        }

    def clean_image(self):
        return _validate_image_file(self.cleaned_data.get("image"))


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.TextInput(
                attrs={
                    "class": "input",
                    "placeholder": "Write a comment...",
                    "autocomplete": "off",
                }
            )
        }


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=60, required=False)
    last_name = forms.CharField(max_length=60, required=False)

    class Meta:
        model = Profile
        fields = ["bio", "location", "website", "avatar_color", "avatar"]
        widgets = {
            "bio": forms.Textarea(attrs={"class": "input", "rows": 3, "placeholder": "Tell others about yourself..."}),
            "location": forms.TextInput(attrs={"class": "input", "placeholder": "Mumbai, India"}),
            "website": forms.URLInput(attrs={"class": "input", "placeholder": "https://yourportfolio.dev"}),
            "avatar_color": forms.Select(attrs={"class": "input"}),
            "avatar": forms.ClearableFileInput(attrs={"class": "file-input", "accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].widget.attrs.setdefault("class", "input")
        self.fields["last_name"].widget.attrs.setdefault("class", "input")
        if self.instance and self.instance.user_id:
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name

    def clean_avatar(self):
        return _validate_image_file(self.cleaned_data.get("avatar"))

    def save(self, commit=True):
        profile = super().save(commit=commit)
        user = profile.user
        user.first_name = self.cleaned_data.get("first_name", "").strip()
        user.last_name = self.cleaned_data.get("last_name", "").strip()
        if commit:
            user.save(update_fields=["first_name", "last_name"])
        return profile
