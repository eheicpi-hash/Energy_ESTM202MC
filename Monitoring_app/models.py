from django.db import models

class Measurement(models.Model):
    timestamp = models.DateTimeField(db_index=True)
    voltage = models.FloatField()      # V
    current = models.FloatField()      # A
    power = models.FloatField()        # W
    duty_cycle = models.FloatField()   # %

    source = models.CharField(max_length=64, blank=True, default="")  # optionnel

    class Meta:
        indexes = [
            models.Index(fields=["timestamp"]),
        ]
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.timestamp} V={self.voltage} I={self.current} P={self.power} D={self.duty_cycle}"