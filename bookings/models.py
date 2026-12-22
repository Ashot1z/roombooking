import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Booking(models.Model):
    """Бронирование переговорной комнаты.

    Повторяющиеся (еженедельные) брони реализованы серией: у всех
    экземпляров серии одинаковый series_id (см. RepeatWeeksForm).
    """

    room = models.ForeignKey(
        'rooms.Room', verbose_name='Комната',
        on_delete=models.CASCADE, related_name='bookings',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Автор',
        on_delete=models.CASCADE, related_name='bookings',
    )
    title = models.CharField('Тема встречи', max_length=200)
    start = models.DateTimeField('Начало')
    end = models.DateTimeField('Окончание')
    participants = models.PositiveIntegerField('Кол-во участников', default=1)
    series_id = models.UUIDField(
        'Идентификатор серии', null=True, blank=True, editable=False, db_index=True,
    )
    created_at = models.DateTimeField('Создана', auto_now_add=True)

    class Meta:
        verbose_name = 'бронирование'
        verbose_name_plural = 'бронирования'
        ordering = ['start']
        indexes = [
            models.Index(fields=['room', 'start', 'end']),
        ]

    def __str__(self) -> str:
        return f'{self.room}: {self.title} ({self.start:%d.%m %H:%M}–{self.end:%H:%M})'

    @property
    def is_past(self) -> bool:
        return self.end < timezone.now()

    def overlaps(self, start, end, queryset=None):
        """Есть ли пересечение с другими бронями этой же комнаты.

        Интервалы считаем полуоткрытыми [start, end): бронь, заканчивающаяся
        в момент начала другой, пересечения не образует.
        """
        qs = (queryset if queryset is not None else Booking.objects.all())
        qs = qs.filter(room=self.room, start__lt=end, end__gt=start)
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        return qs.exists()