# --- Django ---
from django.db import transaction

# --- Local ---
from sanctions.models import AppliedFine
from sanctions.services.points_service import deduct_points


@transaction.atomic
def apply_fine(fine, user, applied_by, message):
    points_deducted = round(fine.recommended_points * float(user.ratio))
    applied = AppliedFine.objects.create(
        fine=fine,
        user=user,
        applied_by=applied_by,
        points_deducted=points_deducted,
        message=message,
    )
    deduct_points(user, points_deducted, applied_by, applied_fine=applied, note=message)
    return applied
