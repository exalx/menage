# --- Django ---
from django.conf import settings
from django.db import models


class TransactionReason(models.TextChoices):
    TASK = 'TASK', 'Tâche validée'
    FINE = 'FINE', 'Amende'
    MANUAL = 'MANUAL', 'Ajustement manuel'


class PointsTransaction(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='transactions',
    )
    amount = models.IntegerField()
    reason = models.CharField(max_length=20, choices=TransactionReason.choices)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='transactions_made',
    )
    performed_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)
    task_registration = models.ForeignKey(
        'schedule.TaskRegistration',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='transactions',
    )
    applied_fine = models.ForeignKey(
        'AppliedFine',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='transactions',
    )

    class Meta:
        verbose_name = 'Transaction de points'
        verbose_name_plural = 'Transactions de points'
        ordering = ['-performed_at']

    def __str__(self):
        sign = '+' if self.amount >= 0 else ''
        return f'{self.user.username} {sign}{self.amount} pts — {self.get_reason_display()}'
