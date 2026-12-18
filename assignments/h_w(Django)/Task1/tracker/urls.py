from django.urls import include, path
from .views import index, project_tasks, task_detail

urlpatterns = [
        path("", index, name="index"),
        path("projects/<slug:slug>/tasks/",project_tasks, name="project_tasks"),
        path("tasks/<int:task_id>/",task_detail, name="task_detail"),
]
