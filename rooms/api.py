"""REST API: список переговорных комнат."""

from django.http import JsonResponse

from .models import Room


def room_list_api(request):
    """GET /api/rooms/ — список активных комнат (JSON)."""
    rooms = Room.objects.filter(is_active=True).order_by('floor', 'name')
    data = [{
        'id': room.id,
        'name': room.name,
        'capacity': room.capacity,
        'floor': room.floor,
        'equipment': room.equipment_list,
        'photo': room.photo.url if room.photo else None,
    } for room in rooms]
    return JsonResponse({'count': len(data), 'results': data})