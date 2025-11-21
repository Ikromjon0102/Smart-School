from django.db import models
from django.core.validators import FileExtensionValidator
import random
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import sys




class School(models.Model):
    name = models.CharField(max_length=255, verbose_name="Maktab nomi")
    address = models.TextField(verbose_name="Manzil")

    def __str__(self):
        return self.name

class Classroom(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    name = models.CharField(max_length=50, verbose_name="Sinf nomi (5-A)")

    def __str__(self):
        return self.name

class Parent(models.Model):
    full_name = models.CharField(max_length=255, verbose_name="Ota-ona F.I.SH")
    phone = models.CharField(max_length=20, verbose_name="Telefon raqam")
    telegram_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telegram ID")
    full_name = models.CharField(max_length=255)
    telegram_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Yangi maydon: Ulanish kodi
    connect_code = models.CharField(max_length=6, blank=True, null=True, unique=True)

    def save(self, *args, **kwargs):
        # Agar kod yo'q bo'lsa, avtomatik 6 xonali kod generatsiya qilamiz
        if not self.connect_code:
            self.connect_code = str(random.randint(100000, 999999))
        super().save(*args, **kwargs)
    def __str__(self):
        return self.full_name

        

class Student(models.Model):
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name="students")
    parent = models.ForeignKey(Parent, on_delete=models.SET_NULL, null=True, related_name="children")
    
    full_name = models.CharField(max_length=255, verbose_name="O'quvchi F.I.SH")
    hikvision_id = models.CharField(max_length=20, unique=True, verbose_name="Terminal ID")
    
    photo = models.ImageField(
        upload_to='students/', 
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg'])],
        verbose_name="Yuz rasmi (JPG)"
    )
    
    is_synced = models.BooleanField(default=False, verbose_name="Terminalga yuklanganmi?")

    def __str__(self):
        return f"{self.full_name} ({self.classroom.name})"

    # --- YANGI SAVE METODI (Rasmni siqish uchun) ---
    def save(self, *args, **kwargs):
        if self.photo:
            # 1. Rasmni ochamiz
            img = Image.open(self.photo)
            
            # 2. Agar rasm PNG bo'lsa, JPG ga o'tkazamiz (Hikvision PNG o'qimaydi)
            if img.mode != 'RGB':
                img = img.convert('RGB')

            # 3. O'lchamini tekshiramiz (Agar eni 800px dan katta bo'lsa kichraytiramiz)
            # Hikvision uchun 600x600 yoki 800x800 yetarli
            if img.width > 800 or img.height > 800:
                output_size = (800, 800)
                img.thumbnail(output_size)

            # 4. Hajmini (KB) tekshirib siqamiz
            output_io = BytesIO()
            quality = 90 # Boshlanish sifati
            
            # Rasmni xotiraga yozib ko'ramiz
            img.save(output_io, format='JPEG', quality=quality)
            
            # Agar hajmi 150KB dan katta bo'lsa, sifatni pasaytirib boramiz
            while output_io.tell() > 150 * 1024 and quality > 10:
                output_io.seek(0)
                output_io.truncate()
                quality -= 10
                img.save(output_io, format='JPEG', quality=quality)

            # 5. Yangi siqilgan rasmni saqlaymiz
            self.photo = InMemoryUploadedFile(
                output_io, 
                'ImageField', 
                f"{self.photo.name.split('.')[0]}.jpg", # Nomini saqlab qolamiz
                'image/jpeg', 
                sys.getsizeof(output_io), 
                None
            )

        super().save(*args, **kwargs)