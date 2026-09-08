# --- Django ---
from django.contrib.auth.models import AbstractUser
from django.db import models

# --- Local ---
from .managers import UserManager


class Role(models.TextChoices):
    RESPO = 'RESPO', 'Respo Ménage'
    POLICEMAN = 'POLICEMAN', 'Policeman'
    USER = 'USER', 'Utilisateur'


class User(AbstractUser):
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    points = models.IntegerField(default=0)
    ratio = models.DecimalField(max_digits=4, decimal_places=2, default=1.00)

    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
