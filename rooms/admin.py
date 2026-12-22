from django.contrib import admin

from .models import Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'floor', 'capacity', 'equipment', 'is_active')
    list_filter = ('floor', 'is_active')
    search_fields = ('name', 'equipment')
    list_editable = ('capacity', 'is_active')