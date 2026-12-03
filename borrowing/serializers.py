from rest_framework import serializers

from borrowing.models import Borrowing
from book.serializers import BookDetailSerializer


class BorrowingListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = [
            "id",
            "borrow_date",
            "expected_return_date",
            "actual_return_date",
            "user",
        ]


class BorrowingRetrieveSerializer(BorrowingListSerializer):
    book = BookDetailSerializer(read_only=True)

    class Meta(BorrowingListSerializer.Meta):
        fields = BorrowingListSerializer.Meta.fields + ["book"]
