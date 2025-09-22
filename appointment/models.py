from django.db import models
from django.core.validators import RegexValidator
from django.contrib.auth.models import User

class Service(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='services/', blank=True, null=True)

    def __str__(self):
        return self.name

class Doctor(models.Model):
    name = models.CharField(max_length=100)
    speciality = models.CharField(max_length=100)
    image = models.ImageField(upload_to='doctors/', blank=True, null=True)
    services = models.ManyToManyField(Service, related_name='doctors')

    def __str__(self):
        return f"Dr. {self.name} ({self.speciality})"

class Appointment(models.Model):
    patient = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    number1 = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^\d+$', message='Phone number must be numeric')]
    )
    number2 = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        validators=[RegexValidator(r'^\d+$', message='Phone number must be numeric')]
    )

    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('doctor', 'date', 'first_name', 'last_name', 'number1')

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.service.name} with {self.doctor or 'Unassigned'} on {self.date}"
