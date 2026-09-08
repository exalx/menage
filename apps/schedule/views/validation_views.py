# --- Django ---
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.decorators import require_role
from accounts.models import Role
from schedule.models import TaskRegistration
from schedule.services.registration_service import (
    cancel_registration,
    validate_registration,
)


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
@require_POST
def validate_registration_view(request, registration_id):
    registration = get_object_or_404(TaskRegistration, pk=registration_id)
    points_override = request.POST.get('points_override')
    points = int(points_override) if points_override and points_override.isdigit() else None
    try:
        validate_registration(registration, request.user, points_override=points)
    except ValueError:
        pass
    return redirect(request.POST.get('next', 'schedule:to_validate'))


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
@require_POST
def cancel_registration_view(request, registration_id):
    registration = get_object_or_404(TaskRegistration, pk=registration_id)
    note = request.POST.get('note', '')
    try:
        cancel_registration(registration, request.user, note=note)
    except ValueError:
        pass
    return redirect(request.POST.get('next', 'schedule:to_validate'))
