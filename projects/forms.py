from django import forms

from .models import Project

DESCRIPTION_ROWS = 6


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
        widgets = {
            "description": forms.Textarea(attrs={"rows": DESCRIPTION_ROWS}),
        }
