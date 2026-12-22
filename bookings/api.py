"""REST API бронирований.

GET  /api/bookings/?date=YYYY-MM-DD[&room=ID] — брони на дату (для календаря);
POST /api/bookings/ — создание брони с проверкой пересечений (нужен вход).
"""

import json
from datetime import datetime, timedelta

from django.http import JsonResponse
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from notifications.models import Notification
from notifications.services import notify
from rooms.models import Room

from .models import Booking


def _parse_dt(value, tz):
    """ISO-строка -> aware-дата в часовом поясе tz (или как указано в строке)."""
    dt = datetime.fromisoformat(str(value))
    return dt if timezone.is_aware(dt) else timezone.make_aware(dt, tz)


def _serialize(booking: Booking) -> dict:
    return {
        'id': booking.id,
        'title': f'{booking.room.name}: {booking.title}',
        'start': booking.start.isoformat(),
        'end': booking.end.isoformat(),
        'extendedProps': {
            'booking_id': booking.id,
            'room_id': booking.room_id,
            'room_name': booking.room.name,
            'author_id': booking.author_id,
            'author': str(booking.author),
            'participants': booking.participants,
            'series_id': str(booking.series_id) if booking.series_id else None,
        },
    }


@require_http_methods(['GET'])
def booking_list_api(request):
    """Брони на дату (?date=YYYY-MM-DD, по умолчанию сегодня) или диапазон
    (?start=ISO&end=ISO — используется FullCalendar). Фильтр по комнате: ?room=ID."""
    qs = Booking.objects.select_related('room', 'author')

    start_iso, end_iso = request.GET.get('start'), request.GET.get('end')
    if start_iso and end_iso:
        try:
            tz = timezone.get_current_timezone()
            range_start = _parse_dt(start_iso, tz)
            range_end = _parse_dt(end_iso, tz)
        except ValueError:
            return JsonResponse({'error': 'Некорректный формат start/end'}, status=400)
        qs = qs.filter(start__lt=range_end, end__gt=range_start)
        date = str(range_start.date())
    else:
        date = parse_date(request.GET.get('date') or '') or timezone.localdate()
        qs = qs.filter(start__date=date)

    room = request.GET.get('room')
    if room and room.isdigit():
        qs = qs.filter(room_id=int(room))
    events = [_serialize(b) for b in qs.order_by('start')]
    return JsonResponse({'date': date, 'count': len(events), 'events': events})


@csrf_exempt  # для демо из curl/браузера без CSRF-токена
@require_http_methods(['POST'])
def booking_create_api(request):
    """Создание брони из JSON. Возвращает 409 при пересечении."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Требуется авторизация'}, status=401)

    try:
        payload = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Некорректный JSON'}, status=400)

    room = Room.objects.filter(
        pk=payload.get('room'), is_active=True).first()
    if room is None:
        return JsonResponse({'error': 'Комната не найдена'}, status=404)

    try:
        tz = timezone.get_current_timezone()
        start = _parse_dt(payload['start'], tz)
        end = _parse_dt(payload['end'], tz)
    except (KeyError, ValueError):
        return JsonResponse(
            {'error': 'Укажите start и end в формате ISO (YYYY-MM-DDTHH:MM)'},
            status=400)

    if end <= start:
        return JsonResponse({'error': 'Окончание должно быть позже начала'},
                            status=400)
    if end.date() != start.date():
        return JsonResponse({'error': 'Бронь должна быть в пределах одного дня'},
                            status=400)

    # Проверка пересечений
    if Booking.objects.filter(room=room, start__lt=end, end__gt=start).exists():
        return JsonResponse(
            {'error': 'Пересечение: комната уже забронирована на это время'},
            status=409)

    booking = Booking.objects.create(
        room=room, author=request.user,
        title=payload.get('title') or 'Без темы',
        start=start, end=end,
        participants=int(payload.get('participants') or 1),
    )
    notify(booking.author, booking, Notification.Type.CREATED)
    return JsonResponse(_serialize(booking), status=201)