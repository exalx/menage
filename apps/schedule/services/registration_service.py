# --- Standard library ---
from datetime import datetime, timezone

# --- Django ---
from django.db import transaction

# --- Local ---
from schedule.models import TaskRegistration, RegistrationStatus, ScheduledTaskStatus
from sanctions.services.points_service import award_points


@transaction.atomic
def register_user(scheduled_task, user):
    if scheduled_task.status != ScheduledTaskStatus.OPEN:
        raise ValueError("Cette tâche n'est plus ouverte aux inscriptions.")
    if TaskRegistration.objects.filter(
        scheduled_task=scheduled_task,
        user=user,
        status__in=[RegistrationStatus.ASSIGNED, RegistrationStatus.VALIDATED],
    ).exists():
        raise ValueError("Vous êtes déjà inscrit à cette tâche.")
    return TaskRegistration.objects.create(scheduled_task=scheduled_task, user=user)


@transaction.atomic
def validate_registration(registration, validated_by, points_override=None):
    if registration.status != RegistrationStatus.ASSIGNED:
        raise ValueError("Seule une inscription en attente peut être validée.")
    points = points_override if points_override is not None else registration.scheduled_task.task.points_awarded
    registration.status = RegistrationStatus.VALIDATED
    registration.validated_by = validated_by
    registration.validated_at = datetime.now(tz=timezone.utc)
    registration.points_awarded = points
    registration.save(update_fields=['status', 'validated_by', 'validated_at', 'points_awarded'])
    award_points(registration.user, points, validated_by, registration=registration)


@transaction.atomic
def cancel_registration(registration, cancelled_by, note=''):
    if registration.status == RegistrationStatus.VALIDATED:
        raise ValueError("Une inscription validée ne peut pas être annulée directement.")
    registration.status = RegistrationStatus.CANCELLED
    registration.note = note
    registration.save(update_fields=['status', 'note'])
