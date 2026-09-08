# --- Django ---
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.decorators import require_role
from accounts.models import Role
from schedule.models import VacationWeek
from schedule.services.vacation_service import declare_vacation, remove_vacation


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def vacation_list(request):
    weeks = VacationWeek.objects.all().order_by('-start_date')
    return render(request, 'schedule/vacation/vacation_list.html', {'weeks': weeks})


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def vacation_declare(request):
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        if start_date and end_date and start_date <= end_date:
            declare_vacation(start_date, end_date)
        return redirect('schedule:vacation_list')
    return render(request, 'schedule/vacation/vacation_form.html')


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
@require_POST
def vacation_remove(request, vacation_id):
    vacation = VacationWeek.objects.filter(pk=vacation_id).first()
    if vacation:
        remove_vacation(vacation)
    return redirect('schedule:vacation_list')
