from django import forms
from django.utils import timezone

from .models import Booking


class BookingForm(forms.ModelForm):
    """Форма брони: дата + время начала/окончания + тема + участники.

    Поле repeat_weeks создаёт серию еженедельных повторов.
    """

    date = forms.DateField(
        label='Дата', widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    start_time = forms.TimeField(
        label='Время начала',
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
    )
    end_time = forms.TimeField(
        label='Время окончания',
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
    )
    repeat_weeks = forms.IntegerField(
        label='Повторять еженедельно (недель)', min_value=1, max_value=12, required=False,
        help_text='Оставьте пустым для разовой брони или укажите число недель',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
    )

    class Meta:
        model = Booking
        fields = ('room', 'title', 'participants')
        widgets = {
            'room': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'participants': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

    def clean(self):
        data = super().clean()
        date = data.get('date')
        start_t, end_t = data.get('start_time'), data.get('end_time')
        room = data.get('room')
        if not (date and start_t and end_t and room):
            return data

        tz = timezone.get_current_timezone()
        start = timezone.make_aware(
            timezone.datetime.combine(date, start_t), tz)
        end = timezone.make_aware(
            timezone.datetime.combine(date, end_t), tz)
        if end <= start:
            raise forms.ValidationError('Время окончания должно быть позже времени начала.')
        if end.date() != date:
            raise forms.ValidationError('Время окончания должно быть в тот же день.')

        # Проверка пересечений с уже существующими бронями
        probe = Booking(room=room)
        qs = Booking.objects.filter(room=room, start__lt=end, end__gt=start)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                'Пересечение: комната уже забронирована на это время. '
                'Выберите другое время или комнату.')

        # Серия не должна пересекаться ни с чем
        weeks = data.get('repeat_weeks')
        if weeks and weeks > 1:
            from datetime import timedelta
            for i in range(1, weeks):
                s2, e2 = start + timedelta(weeks=i), end + timedelta(weeks=i)
                if Booking.objects.filter(room=room, start__lt=e2, end__gt=s2).exists():
                    raise forms.ValidationError(
                        f'Пересечение: {i + 1}-я бронь серии '
                        f'({s2:%d.%m %H:%M}) попадает на занятое время.')

        data['start'] = start
        data['end'] = end
        return data


class RoomFilterForm(forms.Form):
    """Фильтр списка комнат: вместимость, этаж, оборудование."""

    capacity = forms.IntegerField(
        label='Вместимость от', required=False, min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
    )
    floor = forms.IntegerField(
        label='Этаж', required=False, min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
    )
    equipment = forms.CharField(
        label='Оборудование', required=False,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'например, проектор'}),
    )