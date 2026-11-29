from django.db import models


class Role(models.TextChoices):
    USER = "USER", "User"
    DATA_OPERATOR = "DATA_OPERATOR", "Data Operator"
    ADMIN = "ADMIN", "Admin"
