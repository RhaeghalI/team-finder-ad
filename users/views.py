from urllib.parse import urlencode

from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render

from team_finder.utils import paginate

from .forms import LoginForm, ProfileForm, RegisterForm

User = get_user_model()

USER_FILTERS = {
    "owners-of-favorite-projects": "owned_projects__interested_users",
    "owners-of-participating-projects": "owned_projects__participants",
    "interested-in-my-projects": "favorites__owner",
    "participants-of-my-projects": "participated_projects__owner",
}


def register(request):
    form = RegisterForm(request.POST or None)
    if not form.is_valid():
        return render(request, "users/register.html", {"form": form})
    form.save()
    return redirect("users:login")


def login_view(request):
    form = LoginForm(request.POST or None)
    if not form.is_valid():
        return render(request, "users/login.html", {"form": form})
    login(request, form.user)
    return redirect("projects:list")


def logout_view(request):
    logout(request)
    return redirect("projects:list")


def filter_users(request, users):
    selected = request.GET.get("filter", "")
    lookup = USER_FILTERS.get(selected)
    if not request.user.is_authenticated or lookup is None:
        return users, ""
    users = users.filter(**{lookup: request.user}).exclude(pk=request.user.pk)
    return users.distinct(), selected


def user_list(request):
    users, active_filter = filter_users(request, User.objects.all())
    query_prefix = urlencode({"filter": active_filter}) + "&" if active_filter else ""
    page_obj = paginate(request, users)
    context = {
        "participants": page_obj,
        "page_obj": page_obj,
        "active_filter": active_filter,
        "query_prefix": query_prefix,
    }
    return render(request, "users/participants.html", context)


def user_detail(request, pk):
    user = get_object_or_404(
        User.objects.prefetch_related("owned_projects__participants"),
        pk=pk,
    )
    return render(request, "users/user-details.html", {"user": user})


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST or None, request.FILES or None, instance=request.user
    )
    if not form.is_valid():
        return render(request, "users/edit_profile.html", {"form": form})
    form.save()
    return redirect("users:detail", pk=request.user.pk)


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if not form.is_valid():
        return render(request, "users/change_password.html", {"form": form})
    user = form.save()
    update_session_auth_hash(request, user)
    return redirect("users:detail", pk=user.pk)
