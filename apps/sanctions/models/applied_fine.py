# --- Django ---
from django.conf import settings
from django.db import models


class AppliedFine(models.Model):
    fine = models.ForeignKey('Fine', on_delete=models.PROTECT, related_name='applications')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_fines',
    )
    applied_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='applied_fines',
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    points_deducted = models.IntegerField()
    message = models.TextField(help_text="Message visible par l'utilisateur expliquant l'amende.")

    class Meta:
        verbose_name = 'Amende appliquée'
        verbose_name_plural = 'Amendes appliquées'

    def __str__(self):
        return f'{self.fine.name} — {self.user.username} ({self.points_deducted} pts)'
