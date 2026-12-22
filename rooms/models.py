from django.db import models


class Room(models.Model):
    """Переговорная комната."""

    name = models.CharField('Название', max_length=120, unique=True)
    capacity = models.PositiveIntegerField('Вместимость (чел.)', default=4)
    floor = models.PositiveSmallIntegerField('Этаж', default=1)
    # Оборудование перечисляем через запятую: «проектор, ТВ, маркерная доска»
    equipment = models.CharField(
        'Оборудование', max_length=255, blank=True,
        help_text='Перечислите через запятую: проекктор, ТВ, доска',
    )
    photo = models.ImageField('Фото', upload_to='rooms/', blank=True, null=True)
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'переговорная комната'
        verbose_name_plural = 'переговорные комнаты'
        ordering = ['floor', 'name']

    def __str__(self) -> str:
        return f'{self.name} (этаж {self.floor}, {self.capacity} мест)'

    @property
    def equipment_list(self) -> list[str]:
        """Оборудование списком для шаблонов."""
        return [item.strip() for item in self.equipment.split(',') if item.strip()]