# --- Local ---
from schedule.models import Task


def get_all_tasks():
    return Task.objects.all().order_by('name')
