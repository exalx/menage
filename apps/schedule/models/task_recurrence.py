# --- Django ---
from django.db import models


class TimeSlot(models.TextChoices):
    MATIN = 'MATIN', 'Matin'
    MIDI = 'MIDI', 'Midi'
    SOIR = 'SOIR', 'Soir'
    FULL = 'FULL', 'Journée entière'


class TaskRecurrence(models.Model):
    task = models.ForeignKey('Task', on_delete=models.CASCADE, related_name='recurrences')
    day_of_week = models.IntegerField()  # 0=Mon, 6=Sun
    time_slot = models.CharField(max_length=10, choices=TimeSlot.choices)

    class Meta:
        verbose_name = 'Récurrence'
        verbose_name_plural = 'Récurrences'

    def __str__(self):
        days = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
        return f'{self.task.name} — {days[self.day_of_week]} {self.get_time_slot_display()}'
