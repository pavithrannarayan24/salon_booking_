from django.contrib import admin
from .models import Service, Appointment

# Register your models here.
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price")
    list_filter = ("category",)
    search_fields = ("name",)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("client", "service", "date", "time", "created_at")
    list_filter = ("service", "date")
    search_fields = ("client__username", "service__name")