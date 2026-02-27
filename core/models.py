from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    is_subscribed = models.BooleanField(default=False)
    subscription_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.username


class BookingSlot(models.Model):
    slot_time = models.CharField(max_length=100)
    max_capacity = models.IntegerField(default=5)

    def __str__(self):
        return self.slot_time


class Booking(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Washing', 'Washing'),
        ('Completed', 'Completed'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    slot = models.ForeignKey(BookingSlot, on_delete=models.CASCADE)
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    priority = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.slot.slot_time}"


class Rating(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    stars = models.IntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


