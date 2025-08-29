from django.db import models
from django.contrib.auth.models import User


# Create your models here.
class Transaction(models.Model):
    TYPE_CHOICES = [
        ("income", "Przychód"),
        ("expense", "Wydatek"),
    ]

    kwota = models.DecimalField(decimal_places=2, max_digits=10)
    opis = models.TextField()
    kategoria = models.CharField(max_length=50)
    data = models.DateField(auto_now_add=True)
    wlasciciel = models.ForeignKey(User, on_delete=models.CASCADE)
    typ = models.CharField(max_length=7, choices=TYPE_CHOICES, default="expense")

    def __str__(self):
        return f"{self.opis} - {self.kwota} PLN"
