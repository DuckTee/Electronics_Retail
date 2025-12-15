from rest_framework import serializers

from .models import TradeParticipant


class TradeParticipantSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели TradeParticipant.
    """

    supplier_name = serializers.SerializerMethodField()

    def get_supplier_name(self, obj):
        """
        Возвращает имя поставщика для текущего объекта.
        """
        try:
            return obj.supplier.name if obj.supplier else None
        except TradeParticipant.DoesNotExist:
            return None

    def validate_supplier(self, supplier):
        """
        Валидирует поле supplier.
        """
        if not supplier:
            return supplier

        # Запрет участнику самому себе быть поставщиком
        if supplier == self.instance:
            raise serializers.ValidationError("Поставщик не может быть самим объектом.")

        # Проверка на циклы в иерархии поставщиков
        current = supplier
        while current.supplier:
            if current.supplier == self.instance:
                raise serializers.ValidationError("Циклическая ссылка в иерархии.")
            current = current.supplier

        # Запрет участникам 2 уровня быть поставщиками
        if supplier.level == 2:
            raise serializers.ValidationError(
                "Участники уровня 2 не могут быть поставщиками."
            )

        return supplier

    class Meta:
        model = TradeParticipant
        fields = [
            "id",
            "name",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "supplier",
            "supplier_name",
            "debt",
            "created_at",
            "level",
        ]
        read_only_fields = ["created_at", "level"]
        extra_kwargs = {"supplier": {"required": False, "allow_null": True}}
