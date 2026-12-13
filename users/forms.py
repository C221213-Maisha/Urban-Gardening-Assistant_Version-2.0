import re

from django import forms
from django.contrib.auth.hashers import check_password
from django.contrib.auth.password_validation import validate_password

from .models import Farmer

# Bangladeshi mobile numbers: 01, then an operator digit 3-9, then 8 more digits.
PHONE_RE = re.compile(r"^01[3-9]\d{8}$")
PHONE_HELP = "Use an 11-digit mobile number, for example 01712345678."


def clean_phone_value(value):
    phone = re.sub(r"[\s-]", "", value or "")
    if phone.startswith("+880"):
        phone = phone[3:]
    if not PHONE_RE.match(phone):
        raise forms.ValidationError(PHONE_HELP)
    return phone


def clean_name_value(value):
    name = " ".join((value or "").split())
    if len(name) < 2:
        raise forms.ValidationError("Please enter your name.")
    return name


class FarmerSignUpForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}), label="Password", strip=False,
        help_text="At least 8 characters. Not only numbers, and not a common password.")
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}), label="Confirm password", strip=False)

    class Meta:
        model = Farmer
        fields = ['name', 'phone']
        labels = {"name": "Full name", "phone": "Phone number"}
        help_texts = {"phone": "11 digits, for example 01712345678."}
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"type": "tel", "inputmode": "numeric", "autocomplete": "tel",
                                            "placeholder": "01XXXXXXXXX"}),
        }

    def clean_name(self):
        return clean_name_value(self.cleaned_data.get("name"))

    def clean_phone(self):
        phone = clean_phone_value(self.cleaned_data.get("phone"))
        if Farmer.objects.filter(phone=phone).exists():
            raise forms.ValidationError("An account with this phone number already exists. Try logging in.")
        return phone

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "The two passwords do not match.")
        elif password:
            try:
                validate_password(password)
            except forms.ValidationError as e:
                self.add_error("password", e)
        return cleaned_data


class FarmerDetailsForm(forms.Form):
    """Change name, phone or password. The current password is always required."""
    name = forms.CharField(max_length=255)
    phone = forms.CharField(max_length=20)
    current_password = forms.CharField(widget=forms.PasswordInput, strip=False)
    new_password = forms.CharField(widget=forms.PasswordInput, strip=False, required=False)
    confirm_password = forms.CharField(widget=forms.PasswordInput, strip=False, required=False)

    def __init__(self, *args, farmer, **kwargs):
        self.farmer = farmer
        super().__init__(*args, **kwargs)

    def clean_name(self):
        return clean_name_value(self.cleaned_data.get("name"))

    def clean_phone(self):
        phone = clean_phone_value(self.cleaned_data.get("phone"))
        if Farmer.objects.filter(phone=phone).exclude(pk=self.farmer.pk).exists():
            raise forms.ValidationError("Another account already uses this phone number.")
        return phone

    def clean_current_password(self):
        value = self.cleaned_data.get("current_password")
        if not check_password(value, self.farmer.password):
            raise forms.ValidationError("Your current password is not correct.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        new, confirm = cleaned_data.get("new_password"), cleaned_data.get("confirm_password")
        if new or confirm:
            if new != confirm:
                self.add_error("confirm_password", "The two new passwords do not match.")
            else:
                try:
                    validate_password(new)
                except forms.ValidationError as e:
                    self.add_error("new_password", e)
        return cleaned_data
