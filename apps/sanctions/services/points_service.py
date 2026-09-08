# --- Django ---
from django.db import transaction

# --- Local ---
from sanctions.models import PointsTransaction, TransactionReason


@transaction.atomic
def award_points(user, amount, performed_by, registration=None, note=''):
    user.points += amount
    user.save(update_fields=['points'])
    PointsTransaction.objects.create(
        user=user,
        amount=amount,
        reason=TransactionReason.TASK,
        performed_by=performed_by,
        note=note,
        task_registration=registration,
    )


@transaction.atomic
def deduct_points(user, amount, performed_by, applied_fine=None, note=''):
    user.points -= amount
    user.save(update_fields=['points'])
    PointsTransaction.objects.create(
        user=user,
        amount=-amount,
        reason=TransactionReason.FINE,
        performed_by=performed_by,
        note=note,
        applied_fine=applied_fine,
    )


@transaction.atomic
def manual_adjust(user, amount, performed_by, note=''):
    user.points += amount
    user.save(update_fields=['points'])
    PointsTransaction.objects.create(
        user=user,
        amount=amount,
        reason=TransactionReason.MANUAL,
        performed_by=performed_by,
        note=note,
    )
