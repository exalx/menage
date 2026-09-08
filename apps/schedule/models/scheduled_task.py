# --- Django ---
from django.conf import settings
from django.db import models

# --- Local ---
from .task_recurrence import TimeSlot


class ScheduledTaskStatus(models.TextChoices):
    OPEN = 'OPEN', 'Ouvert'
    AWAITING_VALIDATION = 'AWAITING_VALIDATION', 'En attente de validation'
    VALIDATED = 'VALIDATED', 'Validé'
    CANCELLED = 'CANCELLED', 'Annulé'


class ScheduledTask(models.Model):
    task = models.ForeignKey('Task', on_delete=models.CASCADE, related_name='scheduled_tasks')
    date = models.DateField()
    time_slot = models.CharField(max_length=10, choices=TimeSlot.choices)
    status = models.CharField(
        max_length=20,
        choices=ScheduledTaskStatus.choices,
        default=ScheduledTaskStatus.OPEN,
    )
    is_punctual = models.BooleanField(default=False)
    recurrence = models.ForeignKey(
        'TaskRecurrence',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='scheduled_tasks',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_scheduled_tasks',
    )

    class Meta:
        verbose_name = 'Tâche planifiée'
        verbose_name_plural = 'Tâches planifiées'
        ordering = ['date', 'time_slot']

    def __str__(self):
        return f'{self.task.name} — {self.date} {self.get_time_slot_display()}'
