from django.shortcuts import redirect
from django.urls import path

from . import views

urlpatterns = [
    path('', lambda request: redirect('rooms:list'), name='home'),
    path('calendar/', views.CalendarView.as_view(), name='calendar'),
    path('bookings/new/', views.BookingCreateView.as_view(), name='booking_create'),
    path('bookings/<int:pk>/edit/', views.BookingUpdateView.as_view(), name='booking_edit'),
    path('bookings/<int:pk>/cancel/', views.BookingCancelView.as_view(), name='booking_cancel'),
]