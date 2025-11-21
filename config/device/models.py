from django.db import models

# class Terminal(models.Model):
#     school = models.ForeignKey('core.School', on_delete=models.CASCADE)
#     ip_address = models.GenericIPAddressField()
#     port = models.IntegerField(default=80)
#     username = models.CharField(max_length=100, default='admin')
#     password = models.CharField(max_length=100)
#     last_sync = models.DateTimeField(null=True, blank=True)

#     def __str__(self):
#         return f"Terminal: {self.ip_address}"


from django.db import models

class Terminal(models.Model):
    # Yangi maydon: Qaysi eshikligi (Kirish, Chiqish, Oshxona)
    name = models.CharField(max_length=50, verbose_name="Qurilma nomi", default="Asosiy Kirish")
    ip_address = models.GenericIPAddressField()
    port = models.IntegerField(default=80)
    username = models.CharField(max_length=100, default='admin')
    password = models.CharField(max_length=100)
    last_sync = models.DateTimeField(null=True, blank=True)
    
    # Yangi maydon: O'chirib qo'yish uchun
    is_active = models.BooleanField(default=True, verbose_name="Aktivmi?")

    def __str__(self):
        return f"{self.name} ({self.ip_address})"