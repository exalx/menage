# --- Django ---
from django.urls import path

# --- Local ---
from accounts.views.auth_views import login_view, logout_view
from accounts.views.management_views import profile_view, user_edit_view, user_list_view

app_name = 'accounts'

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profil/', profile_view, name='profile'),
    path('utilisateurs/', user_list_view, name='user_list'),
    path('utilisateurs/<int:user_id>/modifier/', user_edit_view, name='user_edit'),
]
