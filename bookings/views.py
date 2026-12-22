import uuid
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, TemplateView, UpdateView

from notifications.models import Notification
from notifications.services import notify
from rooms.models import Room

from .forms import BookingForm
from .models import Booking


class BookingCreateView(LoginRequiredMixin, CreateView):
    """Создание брони (в т.ч. еженедельная серия).

    Комната может быть выбрана заранее через ?room=<id>.
    """

    model = Booking
    form_class = BookingForm
    template_name = 'bookings/booking_form.html'
    success_url = '/calendar/'

    def get_initial(self):
        initial = super().get_initial()
        room_id = self.request.GET.get('room')
        if room_id and Room.objects.filter(pk=room_id, is_active=True).exists():
            initial['room'] = room_id
        return initial

    def form_valid(self, form):
        booking = form.save(commit=False)
        booking.author = self.request.user

        weeks = form.cleaned_data.get('repeat_weeks') or 1
        series_id = uuid.uuid4()
        booking.series_id = series_id

        booking.save()
        notify(booking.author, booking, Notification.Type.CREATED)

        # создаём остальные экземпляры еженедельной серии
        for i in range(1, weeks):
            Booking.objects.create(
                room=booking.room, author=booking.author,
                title=booking.title,
                start=booking.start + timedelta(weeks=i),
                end=booking.end + timedelta(weeks=i),
                participants=booking.participants,
                series_id=series_id,
            )
        messages.success(
            self.request,
            f'Бронь создана' + (f' и продублирована на {weeks} недель вперёд.'
                                if weeks > 1 else '.'))
        return redirect(self.get_success_url())


class BookingOwnerMixin(UserPassesTestMixin):
    """Редактирование/отмена — только автор брони или Manager/Admin."""

    def test_func(self):
        booking = self.get_object()
        user = self.request.user
        return (user.is_authenticated
                and (booking.author_id == user.id or user.is_staff_like))


class BookingUpdateView(LoginRequiredMixin, BookingOwnerMixin, UpdateView):
    model = Booking
    form_class = BookingForm
    template_name = 'bookings/booking_form.html'
    success_url = '/calendar/'

    def get_initial(self):
        initial = super().get_initial()
        if self.object:
            local_start = timezone_localtime(self.object.start)
            initial.update({
                'date': local_start.date(),
                'start_time': local_start.timetz(),
                'end_time': timezone_localtime(self.object.end).timetz(),
            })
        return initial

    def form_valid(self, form):
        form.save()
        notify(self.object.author, self.object, Notification.Type.UPDATED)
        messages.success(self.request, 'Бронирование изменено.')
        return redirect(self.get_success_url())


class BookingCancelView(LoginRequiredMixin, BookingOwnerMixin, View):
    """Отмена брони (POST) + письмо-уведомление."""

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)
        notify(booking.author, booking, Notification.Type.CANCELLED)
        booking.delete()
        messages.success(request, 'Бронирование отменено.')
        return redirect(request.POST.get('next') or 'accounts:profile')


def timezone_localtime(aware_dt):
    """Перевод aware-даты в локальный часовой пояс (для формы)."""
    return timezone.localtime(aware_dt)


class CalendarView(TemplateView):
    """Календарь занятости комнат (FullCalendar, данные с REST API)."""

    template_name = 'bookings/calendar.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['rooms'] = Room.objects.filter(is_active=True).order_by('floor', 'name')
        return ctx