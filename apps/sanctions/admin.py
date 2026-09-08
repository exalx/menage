# --- Django ---
from django.contrib import admin

# --- Local ---
from .models import Fine, AppliedFine, PointsTransaction


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = ('name', 'recommended_points', 'recommended_money')
    search_fields = ('name',)


@admin.register(AppliedFine)
class AppliedFineAdmin(admin.ModelAdmin):
    list_display = ('fine', 'user', 'applied_by', 'points_deducted', 'applied_at')
    list_filter = ('fine',)
    readonly_fields = ('applied_at',)


@admin.register(PointsTransaction)
class PointsTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'reason', 'performed_by', 'performed_at')
    list_filter = ('reason',)
    readonly_fields = ('performed_at',)
