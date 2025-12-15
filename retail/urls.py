from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TradeParticipantViewSet, home

router = DefaultRouter()
router.register(r"nodes", TradeParticipantViewSet)

urlpatterns = [
    path("", home, name="home"),  # Главная страница
    path("api/", include(router.urls)),
]
