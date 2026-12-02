from rest_framework import serializers

from borrowing.models import Borrowing
from book.serializers import BookListSerializer

class BorrowingListSerailizer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ["id", "borow_date", "expected_return_date", "actual_return_date", "user"]


class BorrowingDetailSerialzier(BorrowingListSerailizer):
    book = BookListSerializer(read_only=True)

    class Meta:
        fields = BookListSerializer.Meta.fields