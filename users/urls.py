from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("", views.account, name="account"),
    path("register/", views.register, name="register"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
]