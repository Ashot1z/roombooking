"""Напоминание о бронированиях, начинающихся через 15 минут.

Запуск: python manage.py send_reminders
Из cron/планировщика — каждые 5 минут:
    */5 * * * * cd /path/to/roombooking && python manage.py send_reminders
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from bookings.models import Booking
from notifications.models import Notification
from notifications.services import notify


class Command(BaseCommand):
    help = 'Отправляет напоминания о встречах, начинающихся через 15 минут'

    def handle(self, *args, **options):
        now = timezone.now()
        soon = now + timedelta(minutes=15)

        # брони, которые начнутся в ближайшие 15 минут и ещё не отправлены
        bookings = Booking.objects.filter(
            start__gt=now, start__lte=soon,
        ).exclude(
            notifications__type=Notification.Type.REMINDER,
        ).select_related('room', 'author').distinct()

        count = 0
        for booking in bookings:
            notify(booking.author, booking, Notification.Type.REMINDER)
            count += 1
            self.stdout.write(f'Напоминание отправлено: {booking}')

        self.stdout.write(self.style.SUCCESS(
            f'Готово. Отправлено напоминаний: {count}'))