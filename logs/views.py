from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.views import LoginView
from rest_framework.authtoken.models import Token
from .models import Log
from .forms import CustomUserCreationForm  # import our form
from django.urls import reverse_lazy

@staff_member_required
def log_list(request):
    logs = Log.objects.all()
    return render(request, 'logs/log_list.html', {'logs': logs})

def logout_view(request):
    Token.objects.filter(user=request.user).delete()
    logout(request)
    return redirect('main:home')

def token_logout_view(request):
    """
    Logs out the user and redirects to login page.
    """
    logout(request)
    messages.success(request, "You've been logged out successfully.")
    return redirect('main:login')

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

    def get_success_url(self):
        user = self.request.user
        if user.is_staff:
            return reverse_lazy('main:admin_dashboard')
        return reverse_lazy('main:user_dashboard')

def login_view(request):
    if request.user.is_authenticated:
        # Redirect based on role
        if request.user.is_staff:
            return redirect('main:admin_dashboard')
        return redirect('main:user_dashboard')

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_staff:
                return redirect('main:admin_dashboard')
            return redirect('main:user_dashboard')
        messages.error(request, 'Invalid credentials')

    return render(request, 'registration/login.html', {'form': form})

def signup_view(request):
    if request.user.is_authenticated:
        # Already logged in, send to dashboard
        if request.user.is_staff:
            return redirect('main:admin_dashboard')
        return redirect('main:user_dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Log signup action
            Log.objects.create(user=user, action="signup", details="User registered with email")

            # Auto-login new user
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(request, username=username, password=raw_password)
            if user is not None:
                login(request, user)  # <-- logs them in
                # Redirect to the correct dashboard
                if user.is_staff:
                    return redirect('main:admin_dashboard')
                return redirect('main:user_dashboard')

            # Fallback if authentication fails for some reason
            messages.warning(request, "Account created but login failed, please log in manually.")
            return redirect('main:login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/signup.html', {'form': form})