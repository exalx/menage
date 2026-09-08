# --- Django ---
from django.db import models


class VacationWeek(models.Model):
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        verbose_name = 'Période de vacances'
        verbose_name_plural = 'Périodes de vacances'
        unique_together = ('start_date', 'end_date')

    def __str__(self):
        return f'Vacances {self.start_date} → {self.end_date}'
