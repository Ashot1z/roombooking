from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from bookings.models import Booking
from notifications.models import Notification

from .forms import ProfileForm, RegisterForm


def register(request):
    """Регистрация нового сотрудника."""
    if request.user.is_authenticated:
        return redirect('rooms:list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация завершена. Добро пожаловать!')
            return redirect('rooms:list')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile(request):
    """Личный кабинет: данные пользователя, мои брони, журнал уведомлений."""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные сохранены.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)

    bookings = (Booking.objects.filter(author=request.user)
                .select_related('room').order_by('start'))
    notifications = Notification.objects.filter(user=request.user)[:20]
    return render(request, 'accounts/profile.html', {
        'form': form,
        'bookings': bookings,
        'notifications': notifications,
    })