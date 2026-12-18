from django.http import HttpResponse
from django.shortcuts import render
from .models import Project, Task
from .forms import TaskForm, TaskSearchForm, ProjectForm
from django.shortcuts import render, get_object_or_404, redirect
from django.db import connection
from django.db.models import Count
from django.contrib.auth import get_user_model

def index(request):
    return render(request, "tracker/base.html")


def project_list(request):
    projects = Project.objects.annotate(task_count=Count("tasks"))

    response = render(
        request,
        "tracker/projects/list.html",
        {"projects": projects},
    )

    print("SQL queries:", len(connection.queries))
    return response

def project_tasks(request, slug):
    project = get_object_or_404(Project, slug=slug)
    tasks = project.tasks.all()

    search_form = TaskSearchForm(request.GET or None)

    if search_form.is_valid():
        query = search_form.cleaned_data["query"]
        status = search_form.cleaned_data["status"]
        if query:
            tasks = tasks.filter(title__icontains=query)

        if status:
            tasks = tasks.filter(status=status)

    return render(
        request,
        "tracker/task_list.html",
        {
            "project": project,
            "tasks": tasks,
            "search_form": search_form,
        },
    )


def task_create(request, slug):
    project = get_object_or_404(Project, slug=slug)
    if request.method == "POST":
        form = TaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.save()

            return redirect("project_tasks", slug=project.slug)

    else:
        form = TaskForm()

    return render(
        request,
        "tracker/task_form.html",
        {
            "form": form,
            "project": project,
            "task": None,
        },
    )


def task_edit(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    project = task.project
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()

            return redirect("project_tasks", slug=project.slug)

    else:
        form = TaskForm(instance=task)

    return render(
        request,
        "tracker/task_form.html",
        {
            "form": form,
            "project": project,
            "task": task,
        },
    )


def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    comments = task.comments.all()

    response = render(
        request,
        "tracker/tasks/detail.html",
        {"task": task, "comments": comments},
    )
    print("SQL queries:", len(connection.queries))
    return response

#Task2
def project_create(request):
    owner = get_user_model().objects.order_by("pk").first()
    if request.method == "POST":
        form = ProjectForm(request.POST)

        if form.is_valid():
            project = form.save(commit=False)
            project.owner = owner
            project.save()

            return redirect("project_list")
    else:
        form = ProjectForm()

    return render(request, "tracker/project_form.html", {"form": form})