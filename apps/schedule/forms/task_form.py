# --- Standard library ---
from datetime import timedelta

# --- Django ---
from django import forms

# --- Local ---
from schedule.models import Task, TaskRecurrence, TimeSlot

DAY_CHOICES = [
    (0, 'Lundi'), (1, 'Mardi'), (2, 'Mercredi'),
    (3, 'Jeudi'), (4, 'Vendredi'), (5, 'Samedi'), (6, 'Dimanche'),
]


class TaskForm(forms.ModelForm):
    estimated_duration = forms.CharField(
        label='Durée estimée',
        widget=forms.TextInput(attrs={'placeholder': 'HH:MM'}),
        help_text='Format : heures:minutes (ex: 1:30)',
    )

    class Meta:
        model = Task
        fields = ['name', 'description', 'points_awarded', 'recommended_people', 'estimated_duration']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'name': 'Nom',
            'description': 'Description',
            'points_awarded': 'Points',
            'recommended_people': 'Personnes recommandées',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.estimated_duration:
            total = int(self.instance.estimated_duration.total_seconds())
            h, m = divmod(total // 60, 60)
            self.fields['estimated_duration'].initial = f'{h}:{m:02d}'

    def clean_estimated_duration(self):
        value = self.cleaned_data['estimated_duration']
        try:
            parts = value.strip().split(':')
            hours, minutes = int(parts[0]), int(parts[1])
            return timedelta(hours=hours, minutes=minutes)
        except (ValueError, IndexError):
            raise forms.ValidationError("Format invalide. Utilisez HH:MM (ex: 1:30)")


class RecurrenceForm(forms.Form):
    day_of_week = forms.ChoiceField(choices=DAY_CHOICES, label='Jour')
    time_slot = forms.ChoiceField(choices=TimeSlot.choices, label='Créneau')
