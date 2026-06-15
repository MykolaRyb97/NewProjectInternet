from django.shortcuts import render
from typing import Any

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from orders.models import Order

from .forms import UserProfileForm, UserRegisterForm


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful.")
            return redirect("users:account")

    else:
        form = UserRegisterForm()

    return render(
        request,
        "users/register.html",
        {"form": form},
    )


@login_required
def account(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")

    return render(
        request,
        "users/account.html",
        {"orders": orders},
    )


@login_required
def profile_edit(request):
    if request.method == "POST":
        form = UserProfileForm(request.POST, instance=request.user)

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("users:account")
    else:
        form = UserProfileForm(instance=request.user)

    return render(
        request,
        "users/profile_edit.html",
        {"form": form},
    )
# Create your views here.
