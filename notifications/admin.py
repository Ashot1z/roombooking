from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'type', 'subject', 'sent')
    list_filter = ('type', 'sent')
    search_fields = ('user__username', 'subject')
    readonly_fields = ('user', 'booking', 'type', 'subject', 'message',
                       'sent', 'created_at')