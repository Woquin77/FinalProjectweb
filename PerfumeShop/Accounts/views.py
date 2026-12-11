from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
# Create your views here.
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        messages.error(request, 'Invalid username or password')

    return render(request, 'login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST.get('email', '')
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')

        else:
            try:
                # NEW: refuse weak passwords
                validate_password(password, User(username=username, email=email))
            except ValidationError as error:
                for message in error.messages:
                    messages.error(request, message)
            else:
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )
            messages.success(
                request,
                'Account created successfully!'
            )
            return redirect('login')

    return render(request, 'register.html')


def logout_view(request):
    logout(request)
    return redirect('login')