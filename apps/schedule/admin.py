# --- Django ---
from django.contrib import admin

# --- Local ---
from .models import Task, TaskRecurrence, ScheduledTask, TaskRegistration, VacationWeek


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('name', 'points_awarded', 'recommended_people', 'estimated_duration')
    search_fields = ('name',)


@admin.register(TaskRecurrence)
class TaskRecurrenceAdmin(admin.ModelAdmin):
    list_display = ('task', 'day_of_week', 'time_slot')
    list_filter = ('day_of_week', 'time_slot')


@admin.register(ScheduledTask)
class ScheduledTaskAdmin(admin.ModelAdmin):
    list_display = ('task', 'date', 'time_slot', 'status', 'is_punctual')
    list_filter = ('status', 'time_slot', 'date')
    date_hierarchy = 'date'


@admin.register(TaskRegistration)
class TaskRegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'scheduled_task', 'status', 'points_awarded', 'registered_at')
    list_filter = ('status',)


@admin.register(VacationWeek)
class VacationWeekAdmin(admin.ModelAdmin):
    list_display = ('start_date', 'end_date')
