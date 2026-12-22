from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import (CreateView, DeleteView, ListView,
                                  UpdateView)

from .forms import RoomForm
from .models import Room


class StaffRequiredMixin(UserPassesTestMixin):
    """Доступ к управлению комнатами — только Manager/Admin."""

    def test_func(self):
        return (self.request.user.is_authenticated
                and self.request.user.is_staff_like)


class RoomListView(ListView):
    """Список комнат с фильтрами: вместимость, этаж, оборудование."""

    template_name = 'rooms/room_list.html'
    context_object_name = 'rooms'
    paginate_by = 12

    def get_queryset(self):
        qs = Room.objects.filter(is_active=True)
        capacity = self.request.GET.get('capacity', '')
        floor = self.request.GET.get('floor', '')
        equipment = self.request.GET.get('equipment', '').strip()
        if capacity.isdigit():
            qs = qs.filter(capacity__gte=int(capacity))
        if floor.lstrip('-').isdigit():
            qs = qs.filter(floor=int(floor))
        if equipment:
            qs = qs.filter(equipment__icontains=equipment)
        return qs.order_by('floor', 'name')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['floors'] = (Room.objects.filter(is_active=True)
                         .values_list('floor', flat=True).distinct().order_by('floor'))
        ctx['all_equipment'] = sorted({
            item for room in Room.objects.all() for item in room.equipment_list})
        return ctx


class RoomCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Room
    form_class = RoomForm
    template_name = 'rooms/room_form.html'
    success_url = reverse_lazy('rooms:list')


class RoomUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Room
    form_class = RoomForm
    template_name = 'rooms/room_form.html'
    success_url = reverse_lazy('rooms:list')


class RoomDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Room
    template_name = 'rooms/room_confirm_delete.html'
    success_url = reverse_lazy('rooms:list')