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

    def list(self, request, *args, **kwargs):
        """List all books"""
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        """Get one book by id"""
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """ ""Create new book (only admin)"""
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """Update a book (only admin)"""
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Delete book (only admin)"""
        return super().destroy(request, *args, **kwargs)
