from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from team_finder.utils import paginate

from .forms import ProjectForm
from .models import Project


def project_list(request):
    projects = Project.objects.select_related("owner").prefetch_related("participants")
    page_obj = paginate(request, projects)
    context = {"projects": page_obj, "page_obj": page_obj}
    return render(request, "projects/project_list.html", context)


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants"),
        pk=pk,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if not form.is_valid():
        return render(
            request, "projects/create-project.html", {"form": form, "is_edit": False}
        )
    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    project.participants.add(request.user)
    return redirect("projects:detail", pk=project.pk)


@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        return redirect("projects:detail", pk=pk)
    form = ProjectForm(request.POST or None, instance=project)
    if not form.is_valid():
        return render(
            request, "projects/create-project.html", {"form": form, "is_edit": True}
        )
    form.save()
    return redirect("projects:detail", pk=pk)


@login_required
@require_POST
def complete_project(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse({"error": "Проект не найден"}, status=HTTPStatus.NOT_FOUND)
    if project.owner != request.user or project.status != Project.Status.OPEN:
        return JsonResponse(
            {"error": "Нельзя завершить проект"}, status=HTTPStatus.FORBIDDEN
        )
    project.status = Project.Status.CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@login_required
@require_POST
def toggle_participate(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse({"error": "Проект не найден"}, status=HTTPStatus.NOT_FOUND)
    participant = project.participants.filter(pk=request.user.pk).exists()
    if participant:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)
    return JsonResponse({"status": "ok", "participant": not participant})


@login_required
@require_POST
def toggle_favorite(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse({"error": "Проект не найден"}, status=HTTPStatus.NOT_FOUND)
    favorited = request.user.favorites.filter(pk=pk).exists()
    if favorited:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not favorited})


@login_required
def favorite_list(request):
    projects = request.user.favorites.select_related("owner").prefetch_related(
        "participants"
    )
    return render(request, "projects/favorite_projects.html", {"projects": projects})
