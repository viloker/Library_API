from rest_framework.generics import ListAPIView, RetrieveAPIView

from borrowing.models import Borrowing
from borrowing.serializers import BorrowingListSerializer, BorrowingRetrieveSerializer


class BorrowingListAPIView(ListAPIView):

    queryset = Borrowing.objects.all()
    serializer_class = BorrowingListSerializer


class BorrowingRetrieveAPIView(RetrieveAPIView):

    queryset = Borrowing.objects.select_related("book")
    serializer_class = BorrowingRetrieveSerializer
