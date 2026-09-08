# --- Django ---
from django.urls import path

# --- Local ---
from schedule.views.calendar_views import (
    auto_validate_task_view,
    calendar_week,
    delete_scheduled_task_view,
    register_for_task,
    unregister_from_task,
)
from schedule.views.task_list_views import next_tasks, not_full_tasks, remove_user_from_task_view, to_validate_tasks, today_tasks
from schedule.views.task_management_views import (
    recurrence_delete,
    scheduled_task_create,
    scheduled_task_list_view,
    task_create,
    task_edit,
    task_list_management,
    task_recurrences,
)
from schedule.views.vacation_views import vacation_declare, vacation_list, vacation_remove
from schedule.views.validation_views import cancel_registration_view, validate_registration_view

app_name = 'schedule'

urlpatterns = [
    # --- Calendar ---
    path('', calendar_week, name='calendar'),
    path('aujourd-hui/', today_tasks, name='today'),
    path('prochaines/', next_tasks, name='next'),
    path('incompletes/', not_full_tasks, name='not_full'),
    path('a-valider/', to_validate_tasks, name='to_validate'),

    # --- Registration ---
    path('inscription/<int:scheduled_task_id>/', register_for_task, name='register'),
    path('desinscription/<int:registration_id>/', unregister_from_task, name='unregister'),
    path('valider/<int:registration_id>/', validate_registration_view, name='validate'),
    path('annuler/<int:registration_id>/', cancel_registration_view, name='cancel_registration'),
    path('supprimer-tache/<int:scheduled_task_id>/', delete_scheduled_task_view, name='delete_task'),
    path('auto-valider/<int:scheduled_task_id>/', auto_validate_task_view, name='auto_validate_task'),
    path('tache/<int:scheduled_task_id>/retirer/<int:user_id>/', remove_user_from_task_view, name='remove_user_from_task'),

    # --- Task management ---
    path('taches/', task_list_management, name='task_management'),
    path('taches/nouvelle/', task_create, name='task_create'),
    path('taches/planifiees/', scheduled_task_list_view, name='scheduled_task_list'),
    path('taches/<int:task_id>/modifier/', task_edit, name='task_edit'),
    path('taches/<int:task_id>/recurrences/', task_recurrences, name='task_recurrences'),
    path('recurrences/<int:recurrence_id>/supprimer/', recurrence_delete, name='recurrence_delete'),
    path('ponctuelle/', scheduled_task_create, name='scheduled_task_create'),

    # --- Vacation ---
    path('vacances/', vacation_list, name='vacation_list'),
    path('vacances/declarer/', vacation_declare, name='vacation_declare'),
    path('vacances/<int:vacation_id>/supprimer/', vacation_remove, name='vacation_remove'),
]
