from rest_framework.generics import ListAPIView, RetrieveAPIView

from borrowing.models import Borrowing
from borrowing.serializers import BorrowingListSerailizer, BorrowingDetailSerialzier


class BorrowingAPIView(ListAPIView, RetrieveAPIView):
    queryset = Borrowing.objects.all()

    def get_serializer(self, *args, **kwargs):
        if self.action == "list":
            return BorrowingListSerailizer
        return BorrowingDetailSerialzier
