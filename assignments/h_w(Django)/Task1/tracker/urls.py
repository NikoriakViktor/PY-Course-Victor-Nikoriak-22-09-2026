from django.urls import include, path
from .views import index, project_tasks, task_detail, project_list, task_create, task_edit, project_create

urlpatterns = [
        path("", index, name="index"),
        path("projects/<slug:slug>/tasks/", project_tasks, name="project_tasks"),
        path("projects/<slug:slug>/tasks/create/", task_create, name="task_create"),
        path("tasks/<int:task_id>/edit/", task_edit, name="task_edit"),
        path("projects/", project_list, name="project_list"),
        path("tasks/<int:task_id>/", task_detail, name="task_detail"),
        path("projects/new/", project_create, name="project_create"),
]
