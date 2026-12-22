from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь системы с ролью.

    Employee — обычный сотрудник (бронирует комнаты);
    Manager  — менеджер (управляет комнатами + бронирует);
    Admin    — администратор (полный доступ).
    """

    class Role(models.TextChoices):
        EMPLOYEE = 'EMPLOYEE', 'Сотрудник'
        MANAGER = 'MANAGER', 'Менеджер'
        ADMIN = 'ADMIN', 'Администратор'

    role = models.CharField(
        'Роль', max_length=10, choices=Role.choices, default=Role.EMPLOYEE
    )

    @property
    def is_staff_like(self) -> bool:
        """Может ли управлять комнатами (создавать/редактировать/удалять)."""
        return self.is_superuser or self.role in (self.Role.MANAGER, self.Role.ADMIN)

    def __str__(self) -> str:
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'