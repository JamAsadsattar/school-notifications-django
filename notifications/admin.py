from django.contrib import admin

# Register your models here.
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('notification_info', 'date', 'time', 'valid', 'contact_person_name', 'cell', 'email')
    list_filter = ('valid', 'date')
    search_fields = ('notification_info', 'contact_person_name', 'email', 'cell')