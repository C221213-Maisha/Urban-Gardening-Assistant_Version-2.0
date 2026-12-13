from django.db import models

class Farmer(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=11, unique=True)
    password = models.CharField(max_length=255)

    def __str__(self):
        return self.name

