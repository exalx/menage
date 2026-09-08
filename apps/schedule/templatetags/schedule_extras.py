# --- Django ---
from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    return dictionary.get(key, [])


@register.filter
def active_registration_count(scheduled_task):
    from schedule.models import RegistrationStatus
    return scheduled_task.registrations.filter(
        status__in=[RegistrationStatus.ASSIGNED, RegistrationStatus.VALIDATED]
    ).count()
