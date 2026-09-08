# --- Django ---
from django.conf import settings
from django.db import models


class RegistrationStatus(models.TextChoices):
    ASSIGNED = 'ASSIGNED', 'En attente'
    VALIDATED = 'VALIDATED', 'Validé'
    CANCELLED = 'CANCELLED', 'Annulé'


class TaskRegistration(models.Model):
    scheduled_task = models.ForeignKey(
        'ScheduledTask',
        on_delete=models.CASCADE,
        related_name='registrations',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='registrations',
    )
    registered_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=RegistrationStatus.choices,
        default=RegistrationStatus.ASSIGNED,
    )
    validated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='validations',
    )
    validated_at = models.DateTimeField(null=True, blank=True)
    points_awarded = models.IntegerField(null=True, blank=True)
    note = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Inscription'
        verbose_name_plural = 'Inscriptions'
        unique_together = ('scheduled_task', 'user')

    def __str__(self):
        return f'{self.user.username} — {self.scheduled_task}'
