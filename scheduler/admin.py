from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'date', 'start_time', 'status', 'user')
    list_filter = ('status', 'date')
    search_fields = ('client_name', 'client_email')