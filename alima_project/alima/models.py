from django.db import models
from django.contrib.auth import get_user_model
import uuid
from django.contrib.auth.models import User
from datetime import datetime

User = get_user_model()

class Status(models.Model):
    status = models.CharField(max_length=30)

    def __str__(self):
        return self.status

class Role(models.Model):
    role = models.CharField(max_length=10)

    def __str__(self):
        return self.role

class Profile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    id_user = models.CharField(max_length=100, blank=True)
    nama = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=100, blank=True)
    status = models.ForeignKey(Status, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user} {self.nama}"
    
class JenisIzin(models.Model):
    jenis = models.CharField(max_length=20)

    def __str__(self):
        return self.jenis

class Ticket(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('done', 'Done'),
    ]

    santri = models.ForeignKey(Profile, on_delete=models.CASCADE)
    date_start = models.DateField()
    date_end = models.DateField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    jenis_izin = models.ForeignKey(JenisIzin, on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, unique=True)
    qr_image = models.ImageField(upload_to='qr_codes/', blank=True, null=True)

    def __str__(self):
        return f"Ticket {self.id} - {self.santri.nama}"