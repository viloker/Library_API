from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAdminUser, AllowAny, IsAuthenticated

from book.models import Book
from book.serializers import BookListSerializer, BookDetailSerializer


class BookViewSet(ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = None

    def get_serializer_class(self):
        if self.action == "list":
            return BookListSerializer
        return BookDetailSerializer

    def get_permissions(self):
        if self.action == "list":
            return [AllowAny()]
        if self.action in ["retrieve"]:
            return [IsAuthenticated()]
        return [IsAdminUser()]
