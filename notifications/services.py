"""Сервис уведомлений: письмо + запись в журнал БД."""

from django.conf import settings
from django.core.mail import send_mail

from .models import Notification


def _body(booking, kind: str) -> str:
    when = (f'{booking.start:%d.%m.%Y %H:%M}–{booking.end:%H:%M}')
    common = (
        f'Комната: {booking.room.name} (этаж {booking.room.floor})\n'
        f'Время: {when}\n'
        f'Тема: {booking.title}\n'
        f'Участников: {booking.participants}\n'
        f'Автор: {booking.author.get_full_name() or booking.author.username}\n\n'
    )
    if kind == Notification.Type.CREATED:
        return 'Ваше бронирование создано.\n\n' + common
    if kind == Notification.Type.CANCELLED:
        return 'Ваше бронирование отменено.\n\n' + common
    if kind == Notification.Type.UPDATED:
        return 'Ваше бронирование изменено.\n\n' + common
    if kind == Notification.Type.REMINDER:
        return (
            f'Напоминание: встреча «{booking.title}» начнётся через 15 минут '
            f'({booking.start:%H:%M}, {booking.room.name}).\n\n' + common)
    return common


def notify(user, booking, kind: str) -> Notification:
    """Отправляет письмо и пишет запись в журнал уведомлений."""
    subjects = {
        Notification.Type.CREATED: 'Бронирование создано',
        Notification.Type.CANCELLED: 'Бронирование отменено',
        Notification.Type.UPDATED: 'Бронирование изменено',
        Notification.Type.REMINDER: 'Напоминание: встреча через 15 минут',
    }
    subject = f'[{subjects[kind]}] {booking.room.name}, {booking.start:%d.%m %H:%M}'
    body = _body(booking, kind)

    sent = True
    if user.email:
        try:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email])
        except Exception:
            sent = False  # при недоступности почты всё равно фиксируем в журнале

    return Notification.objects.create(
        user=user, booking=booking, type=kind,
        subject=subject, message=body, sent=sent,
    )