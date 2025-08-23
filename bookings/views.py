from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import Service, Appointment
from .forms import SignUpForm, LoginForm, AppointmentForm

def home(request):
    return render(request, "home.html")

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
        form = AppointmentForm(request.POST, initial={"user": request.user})
        form.current_user = request.user
        if form.is_valid():
            appt = form.save(commit=False)
            appt.client = request.user
            # lock: avoid duplicate by another tab quickly (simple check)
            if Appointment.objects.filter(client=request.user, service=appt.service, date=appt.date, time=appt.time).exists():
                messages.error(request, "That slot is already booked by you.")
                return redirect("my_appointments")
            appt.save()
            messages.success(request, "Appointment booked.")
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
