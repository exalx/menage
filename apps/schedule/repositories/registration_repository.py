# --- Local ---
from schedule.models import RegistrationStatus, ScheduledTaskStatus, TaskRegistration


def get_user_registration(scheduled_task, user):
    return TaskRegistration.objects.filter(
        scheduled_task=scheduled_task, user=user
    ).first()


def get_ASSIGNED_registrations():
    return (
        TaskRegistration.objects
        .filter(
            status=RegistrationStatus.ASSIGNED,
            scheduled_task__status=ScheduledTaskStatus.AWAITING_VALIDATION,
        )
        .select_related('user', 'scheduled_task__task')
        .order_by('scheduled_task__date', 'scheduled_task__time_slot')
    )
