from django.db import migrations, models
import datetime


class Migration(migrations.Migration):

    dependencies = [
        ('schedule', '0002_remove_task_created_by_and_more'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='vacationweek',
            name='schedule_vacat_year_we_3df879_uniq',
        ) if False else migrations.SeparateDatabaseAndState(),
        migrations.AlterUniqueTogether(
            name='vacationweek',
            unique_together=set(),
        ),
        migrations.RemoveField(model_name='vacationweek', name='year'),
        migrations.RemoveField(model_name='vacationweek', name='week_number'),
        migrations.AddField(
            model_name='vacationweek',
            name='start_date',
            field=models.DateField(default=datetime.date(2026, 1, 1)),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='vacationweek',
            name='end_date',
            field=models.DateField(default=datetime.date(2026, 1, 7)),
            preserve_default=False,
        ),
        migrations.AlterUniqueTogether(
            name='vacationweek',
            unique_together={('start_date', 'end_date')},
        ),
        migrations.AlterModelOptions(
            name='vacationweek',
            options={
                'verbose_name': 'Période de vacances',
                'verbose_name_plural': 'Périodes de vacances',
            },
        ),
    ]
