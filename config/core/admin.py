from django.contrib import admin
from django.contrib import messages
from .models import Student, Parent, School, Classroom
from device.models import Terminal
# Tepadagi hikvision_lib.py faylini loyihaga qo'shganingizni faraz qilamiz
from utils.hikvision_lib import HikvisionTerminal 

@admin.action(description='Tanlanganlarni Terminalga yuklash')
def push_to_terminal(modeladmin, request, queryset):
    # Hozircha bitta terminal bilan ishlashni ko'ramiz (keyinchalik kengaytirish mumkin)
    device_conf = Terminal.objects.first()
    
    if not device_conf:
        messages.error(request, "Qurilma sozlamalari topilmadi!")
        return

    # Qurilma bilan ulanish
    hik = HikvisionTerminal(device_conf.ip_address, device_conf.username, device_conf.password)
    
    success_count = 0
    fail_count = 0

    for student in queryset:
        # 1. Userni yaratish
        res_user = hik.add_user(student.hikvision_id, student.full_name)
        
        # 2. Rasmini yuklash (agar rasm bo'lsa)
        if student.photo:
            res_face = hik.set_user_face(student.hikvision_id, student.photo.path)
            
            if res_user['success'] and res_face['success']:
                student.is_synced = True
                student.save()
                success_count += 1
            else:
                fail_count += 1
        else:
            fail_count += 1

    messages.success(request, f"{success_count} ta o'quvchi yuklandi, {fail_count} tasi xato.")

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'classroom', 'hikvision_id', 'is_synced')
    list_filter = ('classroom', 'is_synced')
    actions = [push_to_terminal] # Actionni qo'shamiz

admin.site.register(Classroom)
admin.site.register(School)
admin.site.register(Parent)