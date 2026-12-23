from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FAQItemViewSet, KnowledgeArticleViewSet

router = DefaultRouter()
router.register("knowledge/articles", KnowledgeArticleViewSet, basename="knowledge-articles")
router.register("knowledge/faqs", FAQItemViewSet, basename="knowledge-faqs")

urlpatterns = [
    path("", include(router.urls)),
]
