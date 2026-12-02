from rest_framework import serializers

from borrowing.models import Borrowing
from book.serializers import BookDetailSerializer

class BorrowingListSerailizer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ["id", "borrow_date", "expected_return_date", "actual_return_date", "user"]


class BorrowingDetailSerialzier(BorrowingListSerailizer):
    book = BookDetailSerializer(read_only=True)

    class Meta:
        fields = BorrowingListSerailizer.Meta.fields