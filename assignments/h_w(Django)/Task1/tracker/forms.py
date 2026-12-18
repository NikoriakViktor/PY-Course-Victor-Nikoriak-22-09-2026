"""Starter file for tracker/forms.py -- TaskFlow, the Django forms lesson.

Copy this into your Django app as `tracker/forms.py`. It compiles as it is, so
you can import it immediately; the bodies are what we fill in during class.

Two forms, and the point of the lesson is that they are different kinds:

    TaskSearchForm  filters the task list. Nothing it collects is ever saved,
                    and there is no model behind it -> plain forms.Form.

    TaskForm        creates and edits a Task. Every field maps to a model
                    field and the result goes to the database -> forms.ModelForm.

Rules we do not break, whatever the browser sends us:

    * The browser is not a source of truth. Every constraint that matters is
      checked here, on the server, even when the same constraint also sits in
      the HTML as `required` or `maxlength`.
    * Read values from `form.cleaned_data`, never from `request.POST`.
    * `cleaned_data` does not exist until `is_valid()` has been called.

The validation hooks, in the order Django runs them:

    clean_<fieldname>()  one field, after that field's own validators passed.
                         Return the cleaned value -- whatever you return is
                         what ends up in cleaned_data.
    clean()              all fields together, for rules that need more than
                         one value. Attach errors with self.add_error(...).
"""

from django import forms
from django.utils import timezone

from .models import Project, Task

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200


class TaskSearchForm(forms.Form):
    query = forms.CharField(
        required=False, max_length=100
    )

    status = forms.ChoiceField(
        required=False, choices=[("", "Any")] + list(Task.Status.choices)
    )


class TaskForm(forms.ModelForm):
    title = forms.CharField(
        max_length=MAX_TITLE_LENGTH,
        widget=forms.TextInput()
    )


    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]
        widgets = {
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)

            for name, field in self.fields.items():
                field.widget.attrs["aria-describedby"] = (f"id_{name}_error")

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if len(title) < MIN_TITLE_LENGTH:
            raise forms.ValidationError(
                "Title must contain at least 3 characters."
            )

        return title

    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]

        if (
                due_date
                and due_date < timezone.localdate()
                and due_date != self.instance.due_date
        ):
            raise forms.ValidationError(
                "Due date cannot be in the past."
            )

        return due_date

    def clean(self):
        cleaned_data = super().clean()

        priority = cleaned_data.get("priority")
        due_date = cleaned_data.get("due_date")

        if priority == Task.Priority.URGENT and not due_date:
            self.add_error(
                "due_date",
                "Urgent tasks must have a due date."
            )

        return cleaned_data

# Task2
class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "slug"]


    def clean_slug(self):
        slug = self.cleaned_data["slug"]
        if slug in ["new", "admin"]:
            raise forms.ValidationError("This slug is reserved.")

        return slug