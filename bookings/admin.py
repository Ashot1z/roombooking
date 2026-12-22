from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('title', 'room', 'author', 'start', 'end', 'participants')
    list_filter = ('room',)
    search_fields = ('title', 'author__username', 'room__name')
    date_hierarchy = 'start'