from django.shortcuts import render, redirect, get_object_or_404
from .models import Service, Doctor, Appointment
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from .forms import AppointmentForm
from datetime import date
from django.utils import timezone


def appointment_home(request):
    return render(request, 'home.html')

def map_view(request):
    context = {'GOOGLE_API_KEY': settings.GOOGLE_API_KEY}
    return render(request, 'map.html', context)

def register_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def appointment_list(request):
    appointments = Appointment.objects.filter(patient=request.user).order_by("-created_at")
    return render(request, 'appointment/appointment_list.html', {"appointments": appointments})


@login_required
def book_appointment(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)

            if appointment.date < timezone.now().date():
                messages.error(request, "You cannot book an appointment in the past.")
                return redirect('appointment:book_appointment')

            try:
                appointment.patient = request.user
                appointment.save()
                messages.success(request, "✅ Your appointment has been booked successfully!")
                return redirect('main:user_dashboard')
            except IntegrityError:
                messages.error(request, "This appointment already exists. Please choose another slot.")
                return redirect('appointment:book_appointment')
        else:
            messages.error(request, "❌ There was an error. Please check your input.")
    else:
        form = AppointmentForm()

    return render(request, "appointment/book.html", {"form": form})


def cancel_appointment(request, appointment_id):
    try:
        appointment = Appointment.objects.get(id=appointment_id)
        appointment.delete()
        messages.success(request, "Your appointment has been cancelled successfully!")
    except Appointment.DoesNotExist:
        messages.error(request, "No such appointment exists!")

    # Redirect based on user role
    if request.user.is_superuser:
        return redirect('main:admin_dashboard')
    else:
        return redirect('main:user_dashboard')