from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, status, viewsets
from rest_framework.response import Response

from .models import TradeParticipant
from .serializers import TradeParticipantSerializer


def home(request):
    """
    Функция для отображения главной странички
    """
    return render(request, "home.html", {})


class TradeParticipantViewSet(viewsets.ModelViewSet):
    """
    ViewSet для работы с учатниками торговых операций
    """

    queryset = TradeParticipant.objects.all()
    serializer_class = TradeParticipantSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["country"]  # Фильтрация по стране
    search_fields = ["name", "city"]  # Поиск по наименованию или городу

    def update(self, request, *args, **kwargs):
        """
        Переопределённый метод обновления участника.
        """
        if "debt" in request.data:
            return Response(
                {"error": "Поле 'debt' нельзя обновлять через API."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().update(request, *args, **kwargs)
