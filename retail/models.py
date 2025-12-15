from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class TradeParticipant(models.Model):
    """
    Модель, описывающая звено в цепочке поставок электроники.
    """

    LEVEL_CHOICES = [
        (0, "Завод"),
        (1, "Розничная сеть"),
        (2, "Индивидуальный предприниматель"),
    ]

    name = models.CharField("Название", max_length=255, unique=True)
    email = models.EmailField("Email", unique=True)
    country = models.CharField("Страна", max_length=100)
    city = models.CharField("Город", max_length=100)
    street = models.CharField("Улица", max_length=100)
    house_number = models.CharField("Номер дома", max_length=20)

    supplier = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Поставщик",
        related_name="customers",
    )

    debt = models.DecimalField(
        "Задолженность перед поставщиком", max_digits=10, decimal_places=2, default=0.00
    )

    created_at = models.DateTimeField("Время создания", default=timezone.now)
    level = models.IntegerField("Уровень", editable=False, null=True)

    def clean(self):
        """
        Валидация перед сохранением: проверка на самоссылку, циклы и уровень поставщика.
        """
        # 1. Проверка на самоссылку (поставщик сам себе)
        if self.supplier == self:
            raise ValidationError(
                "Звено не может быть своим поставщиком — это создаёт циклическую ссылку."
            )

        # 2. Проверка на циклы в иерархии поставщиков
        if self.supplier:
            current = self.supplier
            visited = set()
            while current:
                if current.id == self.id:
                    raise ValidationError("Обнаружен цикл в иерархии поставщиков.")
                if current.id in visited:
                    raise ValidationError("Обнаружен цикл в иерархии поставщиков.")
                visited.add(current.id)
                current = current.supplier

        # 3. Проверка, что участник уровня 2 не может быть поставщиком
        if self.customers.exists() and self.level == 2:
            raise ValidationError("Участники уровня 2 (ИП) не могут быть поставщиками.")

    def save(self, *args, **kwargs):
        """
        Сохраняет объект, предварительно вычислив его уровень в иерархии.
        Выполняет валидацию перед сохранением.
        """
        self.clean()  # Запуск валидации

        if self.supplier:
            self.level = self.supplier.level + 1
        else:
            self.level = 0  # Завод
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Звено сети"
        verbose_name_plural = "Звенья сети"


class Product(models.Model):
    """
    Модель, описывающая продукт.
    """

    network_node = models.ForeignKey(
        TradeParticipant,
        on_delete=models.CASCADE,
        verbose_name="Звено сети",
        related_name="products",
    )
    name = models.CharField("Название продукта", max_length=255)
    model = models.CharField("Модель", max_length=100)
    release_date = models.DateField("Дата выхода на рынок")

    def __str__(self):
        return f"{self.name} ({self.model})"

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
