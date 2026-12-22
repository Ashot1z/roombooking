from django import forms

from .models import Room


class RoomForm(forms.ModelForm):
    """Создание/редактирование переговорной комнаты."""

    class Meta:
        model = Room
        fields = ('name', 'capacity', 'floor', 'equipment', 'photo', 'is_active')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'floor': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'equipment': forms.TextInput(attrs={'class': 'form-control'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }