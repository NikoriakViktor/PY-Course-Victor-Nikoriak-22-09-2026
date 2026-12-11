from django.urls import include, path
from .views import index, project_tasks, task_detail, project_list

urlpatterns = [
        path("", index, name="index"),
        path("projects/<slug:slug>/tasks/",project_tasks, name="project_tasks"),
        path("tasks/<int:task_id>/",task_detail, name="task_detail"),
        path("projects/", project_list, name="project_list")
]
