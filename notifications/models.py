from django.conf import settings
from django.db import models


class Notification(models.Model):
    notification_info = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    valid = models.BooleanField(default=True)
    contact_person_name = models.CharField(max_length=120)
    cell = models.CharField(max_length=25)
    email = models.EmailField()
    image = models.ImageField(upload_to='notifications/', blank=True, null=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-time', '-id']

    def __str__(self):
        status = "Valid" if self.valid else "Expired"
        return f"[{status}] {self.notification_info[:45]} ({self.date})"