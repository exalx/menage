# --- Standard library ---
from datetime import date

# --- Django ---
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.decorators import require_role
from accounts.models import Role
from schedule.forms.task_form import RecurrenceForm, TaskForm
from schedule.models import ScheduledTask, Task, TaskRecurrence, TimeSlot
from schedule.repositories.task_repository import get_all_tasks
from schedule.services.schedule_generator import purge_future_unregistered, regenerate_from_recurrence


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def task_list_management(request):
    tasks = get_all_tasks()
    return render(request, 'schedule/task_management/task_list.html', {'tasks': tasks})


@login_required
@require_role(Role.RESPO)
def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('schedule:task_management')
    return render(request, 'schedule/task_management/task_form.html', {'form': form, 'title': 'Nouvelle tâche'})


@login_required
@require_role(Role.RESPO)
def task_edit(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('schedule:task_management')
    return render(request, 'schedule/task_management/task_form.html', {'form': form, 'title': 'Modifier la tâche'})


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def task_recurrences(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    recurrences = task.recurrences.all()
    form = RecurrenceForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        recurrence = TaskRecurrence.objects.create(
            task=task,
            day_of_week=form.cleaned_data['day_of_week'],
            time_slot=form.cleaned_data['time_slot'],
        )
        regenerate_from_recurrence(recurrence)
        return redirect('schedule:task_recurrences', task_id=task_id)

    return render(request, 'schedule/task_management/task_recurrences.html', {
        'task': task,
        'recurrences': recurrences,
        'form': form,
        'day_names': ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'],
    })


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
@require_POST
def recurrence_delete(request, recurrence_id):
    recurrence = get_object_or_404(TaskRecurrence, pk=recurrence_id)
    task_id = recurrence.task_id
    purge_future_unregistered(recurrence)
    recurrence.delete()
    return redirect('schedule:task_recurrences', task_id=task_id)


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def scheduled_task_create(request):
    tasks = get_all_tasks()
    if request.method == 'POST':
        task_id = request.POST.get('task_id')
        task_date = request.POST.get('date')
        time_slot = request.POST.get('time_slot')
        task = get_object_or_404(Task, pk=task_id)
        ScheduledTask.objects.create(
            task=task,
            date=task_date,
            time_slot=time_slot,
            is_punctual=True,
            created_by=request.user,
        )
        return redirect('schedule:calendar')
    return render(request, 'schedule/task_management/scheduled_task_form.html', {
        'tasks': tasks,
        'time_slots': TimeSlot.choices,
    })


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def scheduled_task_list_view(request):
    tasks = (
        ScheduledTask.objects
        .filter(date__gte=date.today())
        .select_related('task', 'recurrence')
        .prefetch_related('registrations__user')
        .order_by('date', 'time_slot')
    )
    return render(request, 'schedule/task_management/scheduled_task_list.html', {'tasks': tasks})
