from rest_framework.generics import RetrieveAPIView, ListCreateAPIView
from rest_framework.permissions import IsAuthenticated

from borrowing.models import Borrowing
from borrowing.serializers import (
    BorrowingListSerializer,
    BorrowingRetrieveSerializer,
    BorrowingCreateSerializer,
)


class BorrowingListCreateAPIView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return BorrowingCreateSerializer
        return BorrowingListSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        if self.request.user.is_staff:
            return Borrowing.objects.select_related("book").order_by("borrow_date")
        return Borrowing.objects.select_related("book").filter(user=self.request.user).order_by("borrow_date")


class BorrowingRetrieveAPIView(RetrieveAPIView):

    queryset = Borrowing.objects.select_related("book")
    serializer_class = BorrowingRetrieveSerializer
    permission_classes = [IsAuthenticated]
