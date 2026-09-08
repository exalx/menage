# --- Django ---
from django.core.management.base import BaseCommand

# --- Local ---
from schedule.services.schedule_generator import generate_next_n_weeks


class Command(BaseCommand):
    help = 'Génère les tâches planifiées pour les prochaines semaines à partir des récurrences.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--weeks',
            type=int,
            default=4,
            help='Nombre de semaines à générer (défaut: 4).',
        )

    def handle(self, *args, **options):
        n = options['weeks']
        created = generate_next_n_weeks(n)
        self.stdout.write(self.style.SUCCESS(f'{created} tâche(s) planifiée(s) créée(s) sur {n} semaine(s).'))
