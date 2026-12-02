from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth import get_user_model

from book.models import Book


class Borrowing(models.Model):

    borrow_date = models.DateField(auto_now_add=True)
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(blank=True, null=True)
    book = models.ForeignKey(Book, related_name="borrowings", on_delete=models.CASCADE)
    user = models.ForeignKey(
        get_user_model(), related_name="borrowings", on_delete=models.SET_NULL, null=True
    )

    def __str__(self):
        return "book: " + self.book.name + "; borow_date: " + self.borow_date
