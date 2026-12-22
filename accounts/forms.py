from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    """Регистрация: стандартный UserCreationForm + выбор роли.

    Роль ADMIN через форму назначить нельзя — только через админ-панель.
    """

    role = forms.ChoiceField(
        label='Роль',
        choices=User.Role.choices[:2],  # только сотрудник и менеджер
        widget=forms.RadioSelect,
        initial=User.Role.EMPLOYEE,
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('password1', 'password2'):
            self.fields[name].widget.attrs['class'] = 'form-control'


class ProfileForm(forms.ModelForm):
    """Личный кабинет: редактирование ФИО и email."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }