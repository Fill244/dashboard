from django import forms
from .models import Site, Task
class SiteForm(forms.ModelForm):
    class Meta:
        model = Site
        fields = ['name', 'domain', 'client_name', 'hosting', 'notes']
        widgets = {'notes': forms.Textarea(attrs={'rows': 3})}
class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['site', 'title', 'description', 'priority', 'due_date']
        widgets = {'due_date': forms.DateInput(attrs={'type':'date'}), 'description': forms.Textarea(attrs={'rows':3})}
