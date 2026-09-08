# --- Django ---
from django.db import models


class Task(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    points_awarded = models.IntegerField()
    recommended_people = models.IntegerField(default=1)
    estimated_duration = models.DurationField()

    class Meta:
        verbose_name = 'Tâche'
        verbose_name_plural = 'Tâches'

    def __str__(self):
        return self.name
