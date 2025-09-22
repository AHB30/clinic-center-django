from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.db import IntegrityError
from appointment.models import Service, Doctor, Appointment
from appointment.forms import AppointmentForm


# Home Page
def home(request):
    """
    Render the homepage with available services and doctors.
    """
    services = Service.objects.all()
    doctors = Doctor.objects.prefetch_related('services').all()
    return render(request, 'main/home.html', {
        'services': services,
        'doctors': doctors,
    })


# User Dashboard
@login_required
def user_dashboard(request):
    """
    Show normal users their appointments and stats.
    """
    # All appointments for this user
    appointments = Appointment.objects.filter(patient=request.user).order_by("-created_at")

    # Upcoming appointments (today or later)
    today = timezone.now().date()
    upcoming = appointments.filter(date__gte=today).order_by("date")

    context = {
        "appointments": appointments,
        "upcoming": upcoming,
    }
    return render(request, "main/user_dashboard.html", context)


# Admin Dashboard
@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    """
    Admin dashboard: show all appointments and total patients.
    """
    all_appointments = Appointment.objects.select_related('patient', 'doctor').all().order_by('-date')
    total_patients = Appointment.objects.exclude(patient__isnull=True).values('patient').distinct().count()

    context = {
        'all_appointments': all_appointments,
        'total_patients': total_patients,
    }
    return render(request, 'main/admin_dashboard.html', context)


# Redirect After Login
def redirect_after_login(request):
    """
    Redirect users after login based on role.
    """
    if request.user.is_staff:
        return redirect("main:admin_dashboard")
    return redirect("main:user_dashboard")


# Book Appointment
@login_required
def book_appointment(request):
    """
    Allow users to book a new appointment.
    """
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user  # Assign logged-in user

            # Prevent booking in the past
            if appointment.date < timezone.now().date():
                messages.error(request, "You cannot book an appointment in the past.")
                return redirect('appointment:book_appointment')

            # Save with unique constraint handling
            try:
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


# Appointment List (Optional)
@login_required
def appointment_list_view(request):
    """
    List appointments: admin sees all, normal users see their own.
    """
    if request.user.is_staff:
        appointments = Appointment.objects.all().order_by("-date")
    else:
        appointments = Appointment.objects.filter(patient=request.user).order_by("-date")

    return render(request, 'appointments/appointment_list.html', {
        'appointments': appointments
    })




