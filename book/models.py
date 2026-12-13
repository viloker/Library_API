from django.db import models


class BookCoverChoices(models.TextChoices):
    HARD = "hard", "HARD"
    SOFT = "soft", "SOFT"


class Book(models.Model):
    title = models.CharField(max_length=128, unique=True)
    author = models.CharField(max_length=128)
    cover = models.CharField(max_length=8, choices=BookCoverChoices.choices)
    inventory = models.PositiveIntegerField()
    daily = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return f"{self.title} - {self.author}"
