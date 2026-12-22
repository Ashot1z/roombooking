from django.conf import settings
from django.db import models


class Notification(models.Model):
    """Журнал отправленных уведомлений (дублирует отправленные письма)."""

    class Type(models.TextChoices):
        CREATED = 'CREATED', 'Создание брони'
        CANCELLED = 'CANCELLED', 'Отмена брони'
        UPDATED = 'UPDATED', 'Изменение брони'
        REMINDER = 'REMINDER', 'Напоминание о начале'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Получатель',
        on_delete=models.CASCADE, related_name='notifications',
    )
    booking = models.ForeignKey(
        'bookings.Booking', verbose_name='Бронирование',
        on_delete=models.CASCADE, related_name='notifications', null=True, blank=True,
    )
    type = models.CharField('Тип', max_length=10, choices=Type.choices)
    subject = models.CharField('Тема письма', max_length=255)
    message = models.TextField('Текст')
    sent = models.BooleanField('Отправлено', default=True)
    created_at = models.DateTimeField('Отправлено в', auto_now_add=True)

    class Meta:
        verbose_name = 'уведомление'
        verbose_name_plural = 'уведомления'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.get_type_display()} → {self.user}'