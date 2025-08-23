from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Service(models.Model):
    CATEGORY_CHOICES = [
        ("men", "Men"),
        ("women", "Women"),
        ("unisex", "Unisex"),
    ]
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, default="unisex")
    image = models.ImageField(upload_to="services/", blank=True, null=True)

    def __str__(self):
        return self.name


class Appointment(models.Model):
    id = models.AutoField(primary_key=True)  # Explicit ID field
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name="appointments")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="appointments")
    date = models.DateField()
    time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    PAYMENT_METHODS = [
        ("cash", "Cash"),
        ("upi", "UPI"),
        ("card", "Card"),
    ]
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default="cash")
    payment_status = models.BooleanField(default=False)  

    class Meta:
        ordering = ["-date", "-time"]
        indexes = [
            models.Index(fields=["date", "time"]),
        ]

    def __str__(self):
        return f"{self.client.username} • {self.service.name} • {self.date} {self.time}"
