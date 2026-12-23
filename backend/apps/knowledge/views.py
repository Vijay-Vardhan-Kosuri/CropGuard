from rest_framework import permissions, serializers, viewsets

from apps.rbac.permissions import HasRBACPermission

from .models import FAQItem, KnowledgeArticle


class KnowledgeArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(
        source="author.full_name", read_only=True, default="CropGuard Editorial"
    )

    class Meta:
        model = KnowledgeArticle
        fields = [
            "id",
            "title",
            "slug",
            "category",
            "crop_name",
            "disease_name",
            "region",
            "season",
            "summary",
            "content",
            "author",
            "author_name",
            "is_published",
            "created_at",
        ]
        read_only_fields = ["id", "author", "created_at"]


class FAQItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQItem
        fields = ["id", "question", "answer", "category", "display_order"]


class KnowledgeArticleViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeArticle.objects.filter(is_published=True)
    serializer_class = KnowledgeArticleSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": "knowledge.view",
        "retrieve": "knowledge.view",
        "create": "knowledge.manage",
        "update": "knowledge.manage",
        "partial_update": "knowledge.manage",
        "destroy": "knowledge.manage",
    }
    filterset_fields = ["category", "crop_name", "region", "season"]
    search_fields = ["title", "summary", "content", "crop_name", "disease_name"]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_destroy(self, instance):
        instance.soft_delete()


class FAQItemViewSet(viewsets.ModelViewSet):
    queryset = FAQItem.objects.all()
    serializer_class = FAQItemSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": "knowledge.view",
        "retrieve": "knowledge.view",
        "create": "knowledge.manage",
        "update": "knowledge.manage",
        "partial_update": "knowledge.manage",
        "destroy": "knowledge.manage",
    }
    filterset_fields = ["category"]
    search_fields = ["question", "answer"]
