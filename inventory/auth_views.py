from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import redirect, render


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        user.is_staff = False
        user.is_superuser = False
        user.is_active = True
        user.save(update_fields=("is_staff", "is_superuser", "is_active"))
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect("dashboard")
    return render(
        request,
        "inventory/auth_form.html",
        {"form": form, "title": "Register", "login_form": AuthenticationForm()},
    )


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard")
    return render(
        request,
        "inventory/auth_form.html",
        {"form": form, "title": "Login", "register_form": UserCreationForm()},
    )
