from django.db import models

from django.contrib.auth import get_user_model

from book.models import Book


class Borrowing(models.Model):

    borrow_date = models.DateField(auto_now_add=True)
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(blank=True, null=True)
    book = models.ForeignKey(Book, related_name="borrowings", on_delete=models.CASCADE)
    user = models.ForeignKey(
        get_user_model(),
        related_name="borrowings",
        on_delete=models.SET_NULL,
        null=True,
    )

    def __str__(self):
        return f"book: {self.book.title}; borrow_date: {self.borrow_date}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(expected_return_date__gte=models.F("borrow_date")),
                name="expected_return_date_after_borrow_date",
            ),
            models.CheckConstraint(
                condition=models.Q(actual_return_date__isnull=True)
                | models.Q(actual_return_date__gte=models.F("borrow_date")),
                name="actual_return_date_not_before_borrow_date",
            ),
        ]
