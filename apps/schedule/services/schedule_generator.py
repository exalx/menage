# --- Standard library ---
from datetime import date, timedelta

# --- Local ---
from schedule.models import (
    ScheduledTask,
    ScheduledTaskStatus,
    TaskRecurrence,
    RegistrationStatus,
    VacationWeek,
)


def _is_vacation_week(year, week_number):
    monday = date.fromisocalendar(year, week_number, 1)
    sunday = monday + timedelta(days=6)
    return VacationWeek.objects.filter(start_date__lte=sunday, end_date__gte=monday).exists()


def _week_start(year, week_number):
    return date.fromisocalendar(year, week_number, 1)


def generate_for_week(year, week_number):
    """Create ScheduledTasks from all recurrences for the given week. Skip vacation weeks."""
    if _is_vacation_week(year, week_number):
        return 0

    monday = _week_start(year, week_number)
    recurrences = TaskRecurrence.objects.select_related('task').all()
    created = 0

    for recurrence in recurrences:
        task_date = monday + timedelta(days=recurrence.day_of_week)
        _, was_created = ScheduledTask.objects.get_or_create(
            recurrence=recurrence,
            date=task_date,
            defaults={
                'task': recurrence.task,
                'time_slot': recurrence.time_slot,
                'is_punctual': False,
            },
        )
        if was_created:
            created += 1

    return created


def generate_next_n_weeks(n=4):
    """Generate ScheduledTasks for the current week and the next n-1 weeks."""
    total = 0
    for offset in range(n):
        target = date.today() + timedelta(weeks=offset)
        iso = target.isocalendar()
        total += generate_for_week(iso.year, iso.week)
    return total


def purge_future_unregistered(recurrence):
    """Delete future OPEN ScheduledTasks for a recurrence that have no active registrations."""
    ScheduledTask.objects.filter(
        recurrence=recurrence,
        date__gte=date.today(),
        status=ScheduledTaskStatus.OPEN,
    ).exclude(
        registrations__status__in=[RegistrationStatus.ASSIGNED, RegistrationStatus.VALIDATED]
    ).delete()


def regenerate_from_recurrence(recurrence):
    """Purge future safe tasks for a recurrence and regenerate the next 4 weeks."""
    purge_future_unregistered(recurrence)
    generate_next_n_weeks(4)


def close_past_tasks():
    return ScheduledTask.objects.filter(
        date__lt=date.today(),
        status=ScheduledTaskStatus.OPEN,
    ).update(status=ScheduledTaskStatus.AWAITING_VALIDATION)