# --- Standard library ---
from datetime import date
from itertools import groupby

# --- Django ---
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.decorators import require_role
from accounts.models import Role, User
from schedule.models import RegistrationStatus, ScheduledTask
from schedule.repositories.registration_repository import get_ASSIGNED_registrations
from schedule.repositories.scheduled_task_repository import (
    get_not_full_tasks,
    get_today_tasks,
    get_upcoming_open_tasks,
)
from schedule.services.scheduled_task_service import remove_user_from_task


def _is_admin(user):
    return user.role in (Role.POLICEMAN, Role.RESPO) or user.is_superuser


def _attach_user_registrations(tasks, user):
    task_list = list(tasks)
    reg_map = {
        reg.scheduled_task_id: reg
        for reg in user.registrations.filter(scheduled_task__in=task_list)
    }
    for task in task_list:
        task.user_registration = reg_map.get(task.id)
    return task_list


def _get_slow_users(n=5):
    users = User.objects.all()
    for u in users:
        ASSIGNED = u.registrations.filter(
            status=RegistrationStatus.ASSIGNED,
        ).aggregate(total=Sum('scheduled_task__task__points_awarded'))['total'] or 0
        u.projected_points = u.points + ASSIGNED
    return sorted(users, key=lambda u: u.projected_points)[:n]


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def today_tasks(request):
    tasks = _attach_user_registrations(get_today_tasks(), request.user)
    return render(request, 'schedule/task_list_today.html', {
        'tasks': tasks,
        'is_admin': True,
        'today': date.today(),
    })


@login_required
def next_tasks(request):
    is_admin = _is_admin(request.user)
    default_tab = 'toutes' if is_admin else 'mes-taches'
    tab = request.GET.get('tab', default_tab)

    all_tasks = _attach_user_registrations(get_upcoming_open_tasks(days=30), request.user)
    my_registrations = request.user.registrations.filter(
        status__in=['ASSIGNED', 'VALIDATED'],
        scheduled_task__date__gte=date.today(),
    ).select_related('scheduled_task__task').order_by('scheduled_task__date')

    return render(request, 'schedule/task_list_next.html', {
        'all_tasks': all_tasks,
        'my_registrations': my_registrations,
        'tab': tab,
        'is_admin': is_admin,
        'today': date.today(),
    })


@login_required
def not_full_tasks(request):
    tasks = _attach_user_registrations(get_not_full_tasks(), request.user)
    slow_users = _get_slow_users(5) if _is_admin(request.user) else []
    return render(request, 'schedule/task_list_not_full.html', {
        'tasks': tasks,
        'is_admin': _is_admin(request.user),
        'today': date.today(),
        'slow_users': slow_users,
    })


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def to_validate_tasks(request):
    registrations = list(get_ASSIGNED_registrations())
    grouped = []
    colors = ['table-info', 'table-warning']
    for i, (task_id, group) in enumerate(groupby(registrations, key=lambda r: r.scheduled_task_id)):
        grouped.append({'regs': list(group), 'color': colors[i % 2]})
    return render(request, 'schedule/validation_list.html', {
        'grouped_registrations': grouped,
        'title': 'Tâches à valider',
    })


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
@require_POST
def remove_user_from_task_view(request, scheduled_task_id, user_id):
    scheduled_task = get_object_or_404(ScheduledTask, pk=scheduled_task_id)
    user_to_remove = get_object_or_404(User, pk=user_id)
    remove_user_from_task(scheduled_task, user_to_remove, request.user)
    return redirect(f"{request.META.get('HTTP_REFERER', '/planning/prochaines/')}?tab=toutes")
