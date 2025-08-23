from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Appointment, Service

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

class LoginForm(AuthenticationForm):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["service", "date", "time","payment_method"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time"}),
            "service": forms.Select(attrs={"class": "form-control"}),
            "payment_method": forms.Select(attrs={"class": "form-control"}),
        }

    # Optional: prevent duplicate booking same service/date/time by same user
    def clean(self):
        cleaned = super().clean()
        user = self.initial.get("user") or self.current_user if hasattr(self, "current_user") else None
        service = cleaned.get("service")
        date = cleaned.get("date")
        time = cleaned.get("time")
        if user and service and date and time:
            exists = Appointment.objects.filter(client=user, service=service, date=date, time=time).exists()
            if exists:
                raise forms.ValidationError("You already booked this slot.")
        return cleaned
