# --- Standard library ---
from datetime import date, timedelta

# --- Django ---
from django.db.models import Count, F, Q

# --- Local ---
from schedule.models import RegistrationStatus, ScheduledTask, ScheduledTaskStatus


def get_week_tasks(year, week_number):
    monday = date.fromisocalendar(year, week_number, 1)
    sunday = monday + timedelta(days=6)
    return (
        ScheduledTask.objects
        .filter(date__range=(monday, sunday))
        .select_related('task')
        .prefetch_related('registrations__user')
        .order_by('date', 'time_slot')
    )


def get_today_tasks():
    return (
        ScheduledTask.objects
        .filter(date=date.today())
        .select_related('task')
        .prefetch_related('registrations__user')
        .order_by('time_slot')
    )


def get_upcoming_open_tasks(days=14):
    today = date.today()
    return (
        ScheduledTask.objects
        .filter(date__gte=today, date__lt=today + timedelta(days=days), status=ScheduledTaskStatus.OPEN)
        .select_related('task')
        .prefetch_related('registrations__user')
        .order_by('date', 'time_slot')
    )


def get_not_full_tasks():
    return (
        ScheduledTask.objects
        .filter(status=ScheduledTaskStatus.OPEN, date__gte=date.today())
        .select_related('task')
        .annotate(
            active_count=Count(
                'registrations',
                filter=Q(registrations__status__in=[
                    RegistrationStatus.ASSIGNED,
                    RegistrationStatus.VALIDATED,
                ])
            )
        )
        .filter(active_count__lt=F('task__recommended_people'))
        .prefetch_related('registrations__user')
        .order_by('date', 'time_slot')
    )
