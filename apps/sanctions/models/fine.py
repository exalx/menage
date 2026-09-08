# --- Django ---
from django.db import models


class Fine(models.Model):
    name = models.CharField(max_length=100)
    explanation = models.TextField()
    recommended_points = models.IntegerField()
    recommended_money = models.DecimalField(max_digits=6, decimal_places=2)

    class Meta:
        verbose_name = 'Amende'
        verbose_name_plural = 'Amendes'

    def __str__(self):
        return self.name
