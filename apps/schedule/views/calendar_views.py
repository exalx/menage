# --- Standard library ---
from datetime import date, timedelta

# --- Django ---
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.models import Role
from schedule.models import RegistrationStatus, ScheduledTask, TaskRegistration, TimeSlot
from schedule.repositories.scheduled_task_repository import get_week_tasks
from schedule.services.registration_service import register_user
from schedule.services.schedule_generator import close_past_tasks
from schedule.services.scheduled_task_service import (
    auto_validate_task,
    delete_scheduled_task,
)

DAYS_FR = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
PART_SLOTS = [TimeSlot.MATIN, TimeSlot.MIDI, TimeSlot.SOIR]


def _is_admin(user):
    return user.role in (Role.POLICEMAN, Role.RESPO) or user.is_superuser


def _build_grid(year, week_number, tasks):
    monday = date.fromisocalendar(year, week_number, 1)
    today = date.today()

    grid = {}
    for i in range(7):
        d = monday + timedelta(days=i)
        grid[d] = {s: [] for s in [TimeSlot.MATIN, TimeSlot.MIDI, TimeSlot.SOIR, TimeSlot.FULL]}

    for task in tasks:
        if task.date in grid and task.time_slot in grid[task.date]:
            grid[task.date][task.time_slot].append(task)

    days = []
    for i in range(7):
        d = monday + timedelta(days=i)
        full_tasks = grid[d][TimeSlot.FULL]
        part_rows = [
            {'label': 'Matin', 'tasks': grid[d][TimeSlot.MATIN]},
            {'label': 'Midi', 'tasks': grid[d][TimeSlot.MIDI]},
            {'label': 'Soir', 'tasks': grid[d][TimeSlot.SOIR]},
        ]
        days.append({
            'date': d,
            'name': DAYS_FR[i],
            'is_today': d == today,
            'is_past': d < today,
            'full_tasks': full_tasks,
            'part_rows': part_rows,
            'has_full': bool(full_tasks),
            'has_part': any(r['tasks'] for r in part_rows),
        })

    return days


def _parse_week_param(param):
    try:
        parts = param.split('-')
        return int(parts[0]), int(parts[1])
    except (AttributeError, IndexError, ValueError):
        return None, None


@login_required
def calendar_week(request):
    close_past_tasks()
    today = date.today()
    iso = today.isocalendar()

    year, week = _parse_week_param(request.GET.get('semaine'))
    if not year:
        year, week = iso.year, iso.week

    tasks = list(get_week_tasks(year, week))

    reg_map = {
        reg.scheduled_task_id: reg
        for reg in request.user.registrations.filter(scheduled_task__in=tasks)
    }
    for task in tasks:
        task.user_registration = reg_map.get(task.id)

    days = _build_grid(year, week, tasks)

    monday = date.fromisocalendar(year, week, 1)
    prev_iso = (monday - timedelta(weeks=1)).isocalendar()
    next_iso = (monday + timedelta(weeks=1)).isocalendar()

    return render(request, 'schedule/calendar_week.html', {
        'days': days,
        'year': year,
        'week': week,
        'prev_week': f'{prev_iso.year}-{prev_iso.week}',
        'next_week': f'{next_iso.year}-{next_iso.week}',
        'is_admin': _is_admin(request.user),
        'today': date.today(),
    })


@login_required
@require_POST
def register_for_task(request, scheduled_task_id):
    scheduled_task = get_object_or_404(ScheduledTask, pk=scheduled_task_id)
    next_url = request.POST.get('next') or request.GET.get('next')
    try:
        registration = register_user(scheduled_task, request.user)
    except ValueError as e:
        if next_url:
            return HttpResponse(f'<span class="text-danger">{e}</span>', status=400)
        return HttpResponse(f'<span class="text-danger">{e}</span>', status=400)
    if next_url and not request.headers.get('HX-Request'):
        from django.shortcuts import redirect
        return redirect(next_url)
    scheduled_task.user_registration = registration
    return render(request, 'schedule/partials/task_card.html', {
        'task': scheduled_task,
        'is_admin': _is_admin(request.user),
        'today': date.today(),
    })


@login_required
@require_POST
def unregister_from_task(request, registration_id):
    registration = get_object_or_404(
        TaskRegistration, pk=registration_id, user=request.user, status=RegistrationStatus.ASSIGNED
    )
    next_url = request.POST.get('next') or request.GET.get('next')
    scheduled_task = registration.scheduled_task
    registration.delete()
    if next_url and not request.headers.get('HX-Request'):
        from django.shortcuts import redirect
        return redirect(next_url)
    scheduled_task.refresh_from_db()
    scheduled_task.user_registration = None
    return render(request, 'schedule/partials/task_card.html', {
        'task': scheduled_task,
        'is_admin': _is_admin(request.user),
        'today': date.today(),
    })


@login_required
@require_POST
def delete_scheduled_task_view(request, scheduled_task_id):
    if not _is_admin(request.user):
        return HttpResponse('', status=403)
    scheduled_task = get_object_or_404(ScheduledTask, pk=scheduled_task_id)
    delete_scheduled_task(scheduled_task, request.user)
    return HttpResponse('')


@login_required
@require_POST
def auto_validate_task_view(request, scheduled_task_id):
    if not _is_admin(request.user):
        return HttpResponse('', status=403)
    scheduled_task = get_object_or_404(ScheduledTask, pk=scheduled_task_id)
    auto_validate_task(scheduled_task, request.user)
    scheduled_task.refresh_from_db()
    scheduled_task.user_registration = request.user.registrations.filter(
        scheduled_task=scheduled_task
    ).first()
    return render(request, 'schedule/partials/task_card.html', {
        'task': scheduled_task,
        'is_admin': _is_admin(request.user),
        'today': date.today(),
    })
