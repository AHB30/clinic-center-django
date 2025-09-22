from datetime import date, timedelta
from django import forms
from .models import Appointment
import datetime
from django.core.exceptions import ValidationError

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['first_name', 'last_name', 'number1', 'number2', 'service', 'doctor', 'date']
        widgets = {
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full border border-gray-300 rounded-md p-2',
                'min': datetime.date.today().strftime('%Y-%m-%d'),
                'max': (datetime.date.today() + datetime.timedelta(days=7)).strftime('%Y-%m-%d')
            }),
        }

    def clean_date(self):
        date = self.cleaned_data.get('date')
        doctor = self.cleaned_data.get('doctor')
        max_per_day = 10  # limit appointments per day per doctor

        if date < datetime.date.today():
            raise ValidationError("You cannot book a past date.")
        if date > datetime.date.today() + datetime.timedelta(days=7):
            raise ValidationError("You can only book up to 7 days in advance.")

        # Count existing appointments for this doctor on the chosen date
        if doctor:
            count = Appointment.objects.filter(date=date, doctor=doctor).count()
            if count >= max_per_day:
                raise ValidationError(f"Doctor {doctor} is fully booked on {date}. Choose another date or doctor.")
        return date

    def clean(self):
        cleaned_data = super().clean()
        first_name = cleaned_data.get('first_name')
        last_name = cleaned_data.get('last_name')
        number1 = cleaned_data.get('number1')
        doctor = cleaned_data.get('doctor')
        date = cleaned_data.get('date')

        # Prevent duplicate appointment for the same person
        if Appointment.objects.filter(
            first_name=first_name,
            last_name=last_name,
            number1=number1,
            doctor=doctor,
            date=date
        ).exists():
            raise ValidationError("This appointment already exists.")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Defensive fetch of booked dates
        raw_dates = Appointment.objects.exclude(date__isnull=True).values_list('date', flat=True)
        booked_dates = set(d.date() if hasattr(d, 'date') else d for d in raw_dates)

        valid_dates = []
        for i in range(30):
            d = date.today() + timedelta(days=i)
            if d.weekday() != 4 and d not in booked_dates:  # Skip Fridays
                valid_dates.append(d.isoformat())

        self.fields['date'].widget.attrs['data-available-dates'] = ','.join(valid_dates)