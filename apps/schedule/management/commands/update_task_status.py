# --- Django ---
from django.core.management.base import BaseCommand

# --- Local ---
from schedule.services.schedule_generator import close_past_tasks

class Command(BaseCommand):
    
    def handle(self, *args, **options):
        n = close_past_tasks()
        self.stdout.write(f'{n} tâche(s) passées en AWAITING_VALIDATION')