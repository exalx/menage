# --- Django ---
from django.urls import path

# --- Local ---
from sanctions.views.fine_views import (
    apply_fine_bulk,
    apply_fine_view,
    delete_transaction_view,
    edit_transaction_view,
    fine_create,
    fine_delete,
    fine_edit,
    manual_adjust_view,
    sanctions_dashboard,
    user_points_view,
)

app_name = 'sanctions'

urlpatterns = [
    path('', sanctions_dashboard, name='dashboard'),
    path('amende/<int:user_id>/', apply_fine_view, name='apply_fine'),
    path('amende/grouper/', apply_fine_bulk, name='apply_fine_bulk'),
    path('ajustement/<int:user_id>/', manual_adjust_view, name='manual_adjust'),
    path('points/<int:user_id>/', user_points_view, name='user_points'),
    path('transaction/<int:transaction_id>/supprimer/', delete_transaction_view, name='delete_transaction'),
    path('transaction/<int:transaction_id>/modifier/', edit_transaction_view, name='edit_transaction'),
    path('type/nouveau/', fine_create, name='fine_create'),
    path('type/<int:fine_id>/modifier/', fine_edit, name='fine_edit'),
    path('type/<int:fine_id>/supprimer/', fine_delete, name='fine_delete'),
]
