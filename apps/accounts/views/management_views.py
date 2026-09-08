# --- Django ---
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.decorators import require_role
from accounts.models import Role, User
from schedule.models import RegistrationStatus


def _projected_points(user):
    ASSIGNED = user.registrations.filter(
        status=RegistrationStatus.ASSIGNED,
    ).aggregate(total=Sum('scheduled_task__task__points_awarded'))['total'] or 0
    return user.points + ASSIGNED


@login_required
def profile_view(request):
    transactions = request.user.transactions.select_related('performed_by').order_by('-performed_at')[:20]
    return render(request, 'accounts/profile.html', {'transactions': transactions})


@login_required
@require_role(Role.RESPO)
def user_list_view(request):
    users = User.objects.all().order_by('last_name', 'first_name')
    for user in users:
        user.projected_points = _projected_points(user)
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
@require_role(Role.RESPO)
def user_edit_view(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        role = request.POST.get('role')
        ratio = request.POST.get('ratio')
        if role in Role.values:
            target_user.role = role
        try:
            target_user.ratio = float(ratio)
        except (TypeError, ValueError):
            pass
        target_user.save(update_fields=['role', 'ratio'])
        return redirect('accounts:user_list')
    return render(request, 'accounts/user_edit.html', {
        'target_user': target_user,
        'roles': Role.choices,
    })
