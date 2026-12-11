from django.http import HttpResponse
from django.shortcuts import render
from .models import Project, Task
from django.shortcuts import get_object_or_404
from django.db import connection
from django.db.models import Count

def index(request):
    return HttpResponse("Tracker App")


def project_tasks(request, slug):
    project = get_object_or_404(Project, slug=slug)
    tasks = project.tasks.all()

    status = request.GET.get("status")

    if status in Task.Status.values:
        tasks = tasks.filter(status=status)

    return render(
        request,
        "tracker/projects/tasks.html",
        {"project": project, "tasks": tasks},
    )

def project_list(request):
    projects = Project.objects.annotate(task_count=Count("tasks"))
    response =  render(request, "tracker/projects/list.html",
                  {"projects": projects})

    print("SQL queries:", len(connection.queries))

    return response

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