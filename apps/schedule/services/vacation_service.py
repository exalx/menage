# --- Standard library ---
from datetime import date, timedelta

# --- Local ---
from schedule.models import RegistrationStatus, ScheduledTask, ScheduledTaskStatus, VacationWeek
from schedule.services.schedule_generator import generate_for_week


def declare_vacation(start_date, end_date):
    VacationWeek.objects.get_or_create(start_date=start_date, end_date=end_date)
    ScheduledTask.objects.filter(
        date__range=(start_date, end_date),
        status=ScheduledTaskStatus.OPEN,
    ).exclude(
        registrations__status__in=[RegistrationStatus.ASSIGNED, RegistrationStatus.VALIDATED]
    ).delete()


def remove_vacation(vacation):
    start_date, end_date = vacation.start_date, vacation.end_date
    vacation.delete()
    current = start_date
    while current <= end_date:
        iso = current.isocalendar()
        generate_for_week(iso.year, iso.week)
        current += timedelta(weeks=1)
