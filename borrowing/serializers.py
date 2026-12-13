from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from borrowing.models import Borrowing
from book.serializers import BookDetailSerializer

from book.models import Book


class BorrowingListSerializer(serializers.ModelSerializer):
    book = serializers.SlugRelatedField(slug_field="title", read_only=True)

    class Meta:
        model = Borrowing
        fields = [
            "id",
            "borrow_date",
            "expected_return_date",
            "actual_return_date",
            "user",
            "book",
        ]


class BorrowingRetrieveSerializer(BorrowingListSerializer):
    book = BookDetailSerializer(read_only=True)


class BorrowingCreateSerializer(serializers.ModelSerializer):
    book = serializers.SlugRelatedField(
        slug_field="title", queryset=Book.objects.filter(inventory__gt=0)
    )

    class Meta:
        model = Borrowing
        fields = [
            "id",
            "borrow_date",
            "expected_return_date",
            "actual_return_date",
            "user",
            "book",
        ]
        extra_kwargs = {
            "user": {"read_only": True},
            "borrow_date": {"read_only": True},
            "actual_return_date": {"read_only": True},
        }

    def create(self, validated_data):
        with transaction.atomic():

            book = Book.objects.select_for_update().get(pk=validated_data["book"].pk)

            if book.inventory <= 0:
                raise serializers.ValidationError(
                    "Book is not available for borrowing."
                )

            book.inventory -= 1
            book.save()

            return super().create(validated_data)

        raise serializers.ValidationError("Failed to create borrowing record.")

    def validate_expected_return_date(self, value):
        if value < timezone.now().date():
            raise serializers.ValidationError(
                "Cannot set expected return date in the past."
            )
        return value

    def validate_book(self, value):
        if value.inventory <= 0:
            raise serializers.ValidationError("Book is not available for borrowing.")
        return value
