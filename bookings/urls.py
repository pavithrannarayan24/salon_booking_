from django.urls import path
from . import views

urlpatterns = [
    path("services/", views.services, name="services"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("book/<int:service_id>/", views.book_appointment, name="book_appointment"),
    path("my-appointments/", views.my_appointments, name="my_appointments"),
    path("staff/dashboard/", views.staff_dashboard, name="staff_dashboard"),
    path("contact/", views.contact, name="contact"),
]
