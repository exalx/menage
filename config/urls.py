# --- Django ---
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('planning/', include('schedule.urls')),
    path('sanctions/', include('sanctions.urls')),
    path('', RedirectView.as_view(url='/planning/', permanent=False)),
]
