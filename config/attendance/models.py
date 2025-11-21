from django.db import models

class Attendance(models.Model):
    student = models.ForeignKey('core.Student', on_delete=models.CASCADE)
    timestamp = models.DateTimeField(verbose_name="Vaqt")
    direction = models.CharField(
        max_length=10, 
        choices=[('in', 'Keldi'), ('out', 'Ketdi')],
        default='in'
    )
    device = models.ForeignKey('device.Terminal', on_delete=models.SET_NULL, null=True)

    class Meta:
        ordering = ['-timestamp']


class DailyAttendance(models.Model):
    student = models.ForeignKey('core.Student', on_delete=models.CASCADE)
    date = models.DateField(verbose_name="Sana")
    
    arrived_at = models.TimeField(verbose_name="Kelgan vaqti", null=True, blank=True)
    left_at = models.TimeField(verbose_name="Ketgan vaqti", null=True, blank=True)
    
    class Meta:
        unique_together = ('student', 'date') # Bir kunda bitta studentga bitta zapis bo'ladi

    def __str__(self):
        return f"{self.student.full_name} - {self.date}"