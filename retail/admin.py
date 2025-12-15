from django.contrib import admin

from .models import Product, TradeParticipant


@admin.register(TradeParticipant)
class TradeParticipantAdmin(admin.ModelAdmin):
    """
    Административный интерфейс для управления участниками торговли (TradeParticipant).
    """

    list_display = (
        "name",
        "city",
        "country",
        "supplier",
        "debt",
        "level",
        "created_at",
    )
    list_filter = ("city", "country", "level")
    search_fields = ("name", "city")
    readonly_fields = ("created_at", "level")

    actions = ["clear_debt"]

    def clear_debt(self, request, queryset):
        queryset.update(debt=0.00)
        self.message_user(request, "Задолженность очищена для выбранных объектов.")

    clear_debt.short_description = "Очистить задолженность"

    # Фильтрация выбора поставщика — исключаем текущий объект
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "supplier":
            object_id = request.resolver_match.kwargs.get("object_id")
            if object_id:
                kwargs["queryset"] = TradeParticipant.objects.exclude(id=object_id)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    # Ссылка на поставщика в списке с проверкой на циклическую ссылку
    def supplier_link(self, obj):
        if obj.supplier:
            if obj.supplier == obj:  # Самоссылка
                return "⚠️ Циклическая ссылка (поставщик = сам объект)"
            return f"<a href='{obj.supplier.id}/change/'>{obj.supplier.name}</a>"
        return "-"

    supplier_link.allow_tags = True
    supplier_link.short_description = "Поставщик"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Административный интерфейс для управления товарами (Product).
    """

    list_display = ("name", "model", "release_date", "network_node")
    list_filter = ("release_date", "network_node")
    search_fields = ("name", "model")
