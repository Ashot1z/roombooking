"""Демо-данные для быстрой проверки и скриншотов.

Запуск: python manage.py seed_demo
Создаёт пользователей, комнаты и несколько броней на сегодня/завтра.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from bookings.models import Booking
from rooms.models import Room


class Command(BaseCommand):
    help = 'Заполняет базу демо-данными (пользователи, комнаты, брони)'

    def handle(self, *args, **options):
        # --- пользователи ---
        admin, created = User.objects.get_or_create(
            username='admin', defaults={
                'email': 'admin@company.ru',
                'first_name': 'Алексей', 'last_name': 'Смирнов',
                'role': User.Role.ADMIN, 'is_staff': True, 'is_superuser': True,
            })
        if created:
            admin.set_password('admin123')
            admin.save()

        manager, created = User.objects.get_or_create(
            username='manager', defaults={
                'email': 'manager@company.ru',
                'first_name': 'Ольга', 'last_name': 'Кузнецова',
                'role': User.Role.MANAGER,
            })
        if created:
            manager.set_password('manager123')
            manager.save()

        employee, created = User.objects.get_or_create(
            username='ivanov', defaults={
                'email': 'ivanov@company.ru',
                'first_name': 'Иван', 'last_name': 'Иванов',
                'role': User.Role.EMPLOYEE,
            })
        if created:
            employee.set_password('ivanov123')
            employee.save()

        # --- комнаты ---
        rooms_data = [
            ('Переговорная «Альфа»', 6, 3, 'проектор, ТВ, маркерная доска'),
            ('Переговорная «Бета»', 4, 3, 'ТВ'),
            ('Переговорная «Гамма»', 10, 2, 'проектор, видеоконференц-связь, доска'),
            ('Переговорная «Дельта»', 8, 1, 'ТВ, маркерная доска'),
            ('Переговорная «Эпсилон»', 2, 4, ''),
        ]
        rooms = []
        for name, cap, floor, equipment in rooms_data:
            room, _ = Room.objects.get_or_create(
                name=name,
                defaults={'capacity': cap, 'floor': floor,
                          'equipment': equipment},
            )
            rooms.append(room)

        # --- брони на сегодня и завтра ---
        today = timezone.localdate()
        tz = timezone.get_current_timezone()

        def at(day, hour, minute=0):
            return timezone.make_aware(
                timezone.datetime(day.year, day.month, day.day, hour, minute), tz)

        bookings_data = [
            (rooms[0], employee, 'Ежедневный стендап', today, 10, 0, 10, 30, 5),
            (rooms[0], manager, 'Планёрка отдела', today, 14, 0, 15, 30, 6),
            (rooms[2], employee, 'Демо для клиента', today, 11, 0, 12, 0, 8),
            (rooms[3], manager, 'Собеседование', today, 16, 0, 17, 0, 2),
            (rooms[1], employee, 'Ретро команды', today + timedelta(days=1),
             13, 0, 14, 0, 4),
        ]
        for room, author, title, day, sh, sm, eh, em, people in bookings_data:
            start, end = at(day, sh, sm), at(day, eh, em)
            if not Booking.objects.filter(room=room, start=start).exists():
                Booking.objects.create(
                    room=room, author=author, title=title,
                    start=start, end=end, participants=people,
                )

        self.stdout.write(self.style.SUCCESS(
            'Демо-данные созданы.\n'
            'Пользователи: admin/admin123, manager/manager123, ivanov/ivanov123'
        ))