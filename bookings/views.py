from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import Service, Appointment
from .forms import SignUpForm, LoginForm, AppointmentForm
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Appointment
import time
def home(request):
    return render(request, "home.html")
def admin_login_redirect(request):
    if request.user.is_superuser:
        time.sleep(3)  # waits 3 seconds before redirect
        return redirect('home')

def services(request):
    category = request.GET.get("category")
    qs = Service.objects.all().order_by("name")
    if category in {"men", "women", "unisex"}:
        qs = qs.filter(category=category)

    context = {
        "services": qs,
        "active_category": category or "all",
        "counts": {
            "all": Service.objects.count(),
            "men": Service.objects.filter(category="men").count(),
            "women": Service.objects.filter(category="women").count(),
            "unisex": Service.objects.filter(category="unisex").count(),
        },
    }
    return render(request, "services.html", context)

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created. Welcome!")
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "signup.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully.")
            return redirect("home")
        messages.error(request, "Invalid credentials.")
    else:
        form = LoginForm()
    return render(request, "login.html", {"form": form})

def logout_view(request):
    logout(request)
    messages.info(request, "Logged out.")
    return redirect("home")

@login_required
def book_appointment(request, service_id):
    service = get_object_or_404(Service, pk=service_id)

    if request.method == "POST":
        form = AppointmentForm(request.POST, initial={"service": service})
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.client = request.user
            appointment.service = service  # Ensure correct service

            # Avoid duplicate booking for same slot
            if Appointment.objects.filter(
                client=request.user,
                service=appointment.service,
                date=appointment.date,
                time=appointment.time,
            ).exists():
                messages.error(request, "That slot is already booked by you.")
                return redirect("my_appointments")

            # ✅ Add payment handling here
            appointment.payment_status = True  # Simulate payment success
            # appointment.payment_method already comes from form

            appointment.save()
            messages.success(request, f"Appointment booked for {service.name} with payment successful!")
            return redirect("my_appointments")
    else:
        form = AppointmentForm(initial={"service": service})

    return render(request, "book_appointment.html", {"form": form, "service": service})


@login_required
def my_appointments(request):
    appts = Appointment.objects.filter(client=request.user).order_by("-date", "-time")
    return render(request, "my_appointments.html", {"appointments": appts})

@login_required
def staff_dashboard(request):
    if request.user.is_staff:
        appts = Appointment.objects.all().order_by("date", "time")
    else:
        appts = Appointment.objects.none()
        messages.info(request, "Staff only area.")
    return render(request, "staff_dashboard.html", {"appointments": appts})
from django.shortcuts import render

def contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        message = request.POST.get("message")
        # 🔹 Save to DB or send email here
        return render(request, "contact.html", {"success": True})
    return render(request, "contact.html")


# check if user is staff or admin
def is_staff_or_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_staff_or_admin)
def delete_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.delete()
    messages.success(request, "Appointment deleted successfully.")
    return redirect("home")

    