# --- Django ---
from django.db import transaction

# --- Local ---
from schedule.models import RegistrationStatus, TaskRegistration
from schedule.services.registration_service import validate_registration
from sanctions.services.points_service import manual_adjust


@transaction.atomic
def delete_scheduled_task(scheduled_task, deleted_by):
    registrations = TaskRegistration.objects.filter(
        scheduled_task=scheduled_task
    ).select_related('user')

    for reg in registrations:
        if reg.status == RegistrationStatus.VALIDATED and reg.points_awarded:
            manual_adjust(
                reg.user,
                -reg.points_awarded,
                deleted_by,
                note=f'Suppression tâche: {scheduled_task.task.name}',
            )
            reg.status = RegistrationStatus.CANCELLED
            reg.save(update_fields=['status'])
        elif reg.status == RegistrationStatus.ASSIGNED:
            reg.status = RegistrationStatus.CANCELLED
            reg.save(update_fields=['status'])

    scheduled_task.delete()


@transaction.atomic
def auto_validate_task(scheduled_task, validated_by):
    ASSIGNED = TaskRegistration.objects.filter(
        scheduled_task=scheduled_task,
        status=RegistrationStatus.ASSIGNED,
    ).select_related('user', 'scheduled_task__task')

    for reg in ASSIGNED:
        validate_registration(reg, validated_by)


@transaction.atomic
def remove_user_from_task(scheduled_task, user_to_remove, removed_by):
    reg = TaskRegistration.objects.filter(
        scheduled_task=scheduled_task, user=user_to_remove
    ).first()
    if not reg:
        return
    if reg.status == RegistrationStatus.VALIDATED and reg.points_awarded:
        manual_adjust(
            user_to_remove,
            -reg.points_awarded,
            removed_by,
            note=f'Retrait tâche: {scheduled_task.task.name}',
        )
    reg.status = RegistrationStatus.CANCELLED
    reg.save(update_fields=['status'])
