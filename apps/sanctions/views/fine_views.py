# --- Django ---
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

# --- Local ---
from accounts.decorators import require_role
from accounts.models import Role, User
from sanctions.models import Fine, PointsTransaction
from sanctions.services.fine_service import apply_fine
from sanctions.services.points_service import manual_adjust


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def sanctions_dashboard(request):
    fines = Fine.objects.all().order_by('name')
    users = User.objects.all().order_by('last_name', 'first_name')
    return render(request, 'sanctions/dashboard.html', {
        'fines': fines,
        'users': users,
    })


@login_required
@require_role(Role.RESPO)
def fine_create(request):
    if request.method == 'POST':
        Fine.objects.create(
            name=request.POST['name'],
            explanation=request.POST.get('explanation', ''),
            recommended_points=int(request.POST.get('recommended_points', 0)),
            recommended_money=request.POST.get('recommended_money', '0'),
        )
        return redirect('sanctions:dashboard')
    return render(request, 'sanctions/fine_form.html', {'action': 'Créer'})


@login_required
@require_role(Role.RESPO)
def fine_edit(request, fine_id):
    fine = get_object_or_404(Fine, pk=fine_id)
    if request.method == 'POST':
        fine.name = request.POST['name']
        fine.explanation = request.POST.get('explanation', '')
        fine.recommended_points = int(request.POST.get('recommended_points', 0))
        fine.recommended_money = request.POST.get('recommended_money', '0')
        fine.save()
        return redirect('sanctions:dashboard')
    return render(request, 'sanctions/fine_form.html', {'fine': fine, 'action': 'Modifier'})


@login_required
@require_role(Role.RESPO)
@require_POST
def fine_delete(request, fine_id):
    get_object_or_404(Fine, pk=fine_id).delete()
    return redirect('sanctions:dashboard')


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def apply_fine_bulk(request):
    fines = Fine.objects.all()
    users = User.objects.all().order_by('last_name', 'first_name')
    if request.method == 'POST':
        fine_id = request.POST.get('fine_id')
        message = request.POST.get('message', '')
        user_ids = request.POST.getlist('user_ids')
        fine = get_object_or_404(Fine, pk=fine_id)
        for uid in user_ids:
            user = User.objects.filter(pk=uid).first()
            if user:
                apply_fine(fine, user, request.user, message)
        return redirect('sanctions:dashboard')
    return render(request, 'sanctions/bulk_apply.html', {'fines': fines, 'users': users})


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def apply_fine_view(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    fines = Fine.objects.all()
    if request.method == 'POST':
        fine_id = request.POST.get('fine_id')
        message = request.POST.get('message', '')
        fine = get_object_or_404(Fine, pk=fine_id)
        apply_fine(fine, target_user, request.user, message)
        return redirect('sanctions:user_points', user_id=user_id)
    return render(request, 'sanctions/apply_fine_form.html', {
        'target_user': target_user,
        'fines': fines,
    })


@login_required
@require_role(Role.POLICEMAN, Role.RESPO)
def manual_adjust_view(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        amount = request.POST.get('amount', '0')
        note = request.POST.get('note', '')
        try:
            amount = int(amount)
        except ValueError:
            amount = 0
        if amount != 0:
            manual_adjust(target_user, amount, request.user, note=note)
        return redirect('sanctions:user_points', user_id=user_id)
    return render(request, 'sanctions/manual_adjust_form.html', {'target_user': target_user})


@login_required
def user_points_view(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    transactions = target_user.transactions.select_related('performed_by').order_by('-performed_at')
    return render(request, 'sanctions/user_points.html', {
        'target_user': target_user,
        'transactions': transactions,
    })


@login_required
@require_role(Role.RESPO)
@require_POST
def delete_transaction_view(request, transaction_id):
    tx = get_object_or_404(PointsTransaction, pk=transaction_id)
    user = tx.user
    user.points -= tx.amount
    user.save(update_fields=['points'])
    tx.delete()
    return redirect('sanctions:user_points', user_id=user.id)


@login_required
@require_role(Role.RESPO)
def edit_transaction_view(request, transaction_id):
    tx = get_object_or_404(PointsTransaction, pk=transaction_id)
    if request.method == 'POST':
        tx.note = request.POST.get('note', '')
        tx.save(update_fields=['note'])
        return redirect('sanctions:user_points', user_id=tx.user_id)
    return render(request, 'sanctions/edit_transaction.html', {'tx': tx})
