from django.shortcuts import render
from django.utils import timezone
from device.models import Terminal
from utils.hikvision_lib import HikvisionTerminal
from utils.telegram_utils import send_telegram_message
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from .models import Student
from attendance.models import DailyAttendance
from .models import Student, Classroom
from attendance.models import DailyAttendance
from device.models import Terminal
from datetime import datetime, timedelta

def dashboard_view(request):
    # 1. SANANI ANIQLASH
    date_str = request.GET.get('date')
    
    if date_str:
        try:
            # Foydalanuvchi tanlagan sana (Masalan: 2025-11-19)
            selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            selected_date = timezone.now().date()
    else:
        # Default: Bugun
        selected_date = timezone.now().date()

    # 2. QUERYLARNI "SELECTED_DATE" GA MOSLASH
    
    total_students = Student.objects.count()
    
    # Tanlangan kundagi davomat
    present_students_count = DailyAttendance.objects.filter(date=selected_date).count()
    absent_students_count = total_students - present_students_count
    
    if total_students > 0:
        attendance_percentage = round((present_students_count / total_students * 100), 1)
    else:
        attendance_percentage = 0

    # 3. GRAFIK (Tanlangan sanadan oldingi 7 kun)
    last_7_days = []
    attendance_data = []
    
    for i in range(6, -1, -1):
        day = selected_date - timedelta(days=i)
        day_str = day.strftime("%d.%m")
        last_7_days.append(day_str)
        
        count = DailyAttendance.objects.filter(date=day).count()
        attendance_data.append(count)

    # 4. SINFLAR KESIMI (Tanlangan sana bo'yicha)
    classrooms = Classroom.objects.all()
    class_stats = []

    for room in classrooms:
        c_total = room.students.count()
        # Shu kuni kelganlar
        c_present = DailyAttendance.objects.filter(student__classroom=room, date=selected_date).count()
        
        if c_total > 0:
            c_percent = round((c_present / c_total * 100), 1)
        else:
            c_percent = 0
            
        class_stats.append({
            'name': room.name,
            'total': c_total,
            'present': c_present,
            'absent': c_total - c_present,
            'percent': c_percent
        })
    
    class_stats.sort(key=lambda x: x['percent'], reverse=True)

    context = {
        "selected_date": selected_date.strftime("%Y-%m-%d"), # Templateda ishlatish uchun
        "total_students": total_students,
        "present_today": present_students_count,
        "absent_today": absent_students_count,
        "percentage": attendance_percentage,
        "labels_chart": last_7_days,
        "data_chart": attendance_data,
        "class_stats": class_stats 
    }
    
    return render(request, 'dashboard.html', context)


from django.shortcuts import render, redirect
from .models import Student, Classroom

def student_list(request):
    # Sinflar bo'yicha filter qilish imkoniyati (GET request)
    class_id = request.GET.get('class_id')
    
    if class_id:
        students = Student.objects.filter(classroom_id=class_id).select_related('classroom', 'parent')
    else:
        students = Student.objects.all().select_related('classroom', 'parent')
    
    classrooms = Classroom.objects.all()
    
    context = {
        'students': students,
        'classrooms': classrooms,
        'selected_class': int(class_id) if class_id else None
    }
    return render(request, 'core/student_list.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from datetime import datetime
from .models import Student, Classroom
from .forms import StudentForm
from attendance.models import DailyAttendance

# --- STUDENT CRUD ---

def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    # O'quvchining barcha davomat tarixi (yangi sanadan eskiga)
    history = DailyAttendance.objects.filter(student=student).order_by('-date')
    
    # Statistika
    total_days = history.count()
    # Bu oy kelgan kunlari
    current_month = timezone.now().month
    month_days = history.filter(date__month=current_month).count()

    context = {
        'student': student,
        'history': history,
        'total_days': total_days,
        'month_days': month_days
    }
    return render(request, 'core/student_detail.html', context)

def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "O'quvchi muvaffaqiyatli qo'shildi!")
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'core/student_form.html', {'form': form, 'title': "Yangi O'quvchi"})

def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            # Agar rasm o'zgarsa, is_synced ni False qilish kerak (qayta yuklash uchun)
            if 'photo' in form.changed_data:
                student.is_synced = False
            form.save()
            messages.success(request, "Ma'lumotlar yangilandi!")
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'core/student_form.html', {'form': form, 'title': "Tahrirlash"})

def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    messages.warning(request, "O'quvchi o'chirildi!")
    return redirect('student_list')

# --- DAVOMAT VIEW ---

def attendance_list(request):
    # Filtrlarni olish
    date_str = request.GET.get('date')
    class_id = request.GET.get('class_id')

    # Sana bo'yicha (Default: Bugun)
    if date_str:
        selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    else:
        selected_date = timezone.now().date()

    # Queryset
    attendances = DailyAttendance.objects.filter(date=selected_date).select_related('student', 'student__classroom')

    # Sinf bo'yicha filter
    if class_id:
        attendances = attendances.filter(student__classroom_id=class_id)

    # Sinflar ro'yxati (Dropdown uchun)
    classrooms = Classroom.objects.all()

    context = {
        'attendances': attendances,
        'classrooms': classrooms,
        'selected_date': selected_date.strftime("%Y-%m-%d"),
        'selected_class': int(class_id) if class_id else None
    }
    return render(request, 'core/attendance_list.html', context)


# Kerakli importlar (fayl tepasiga)
from device.models import Terminal
from utils.hikvision_lib import HikvisionTerminal

from utils.sync_service import run_attendance_sync # Import

def sync_attendance(request):
    # Shunchaki tayyor servisni chaqiramiz
    try:
        run_attendance_sync()
        messages.success(request, "Sinxronizatsiya bajarildi! (Batafsil ma'lumot terminalda)")
    except Exception as e:
        messages.error(request, f"Xatolik: {e}")
        
    return redirect('attendance_list')


from .models import Parent
# Bu funksiyani qo'shing
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy

class ParentCreateView(CreateView):
    model = Parent
    fields = ['full_name', 'phone'] # telegram_id va code avtomatik bo'ladi
    template_name = 'core/parent_form.html'
    success_url = reverse_lazy('student_create') # Muvaffaqiyatli bo'lsa user formaga qaytadi

    def form_valid(self, form):
        messages.success(self.request, "Ota-ona qo'shildi! Endi ro'yxatdan tanlang.")
        return super().form_valid(form)

import requests
from requests.auth import HTTPDigestAuth
import json
import uuid
from datetime import datetime
from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone

from .models import Student
from attendance.models import DailyAttendance
from device.models import Terminal
from utils.telegram_utils import send_telegram_message

# def sync_to_terminal(request):
    # device_conf = Terminal.objects.first()
    # if not device_conf:
    #     messages.error(request, "Terminal sozlanmagan!")
    #     return redirect('attendance_list')

    # # Vaqtni to'g'irlash (Mahalliy vaqt)
    # now = timezone.localtime(timezone.now())
    # start_time = now.replace(hour=0, minute=0, second=0).strftime("%Y-%m-%dT%H:%M:%S")
    # end_time = now.strftime("%Y-%m-%dT%H:%M:%S")

    # url = f"http://{device_conf.ip_address}:{device_conf.port}/ISAPI/AccessControl/AcsEvent?format=json"
    
    # # Pagination o'zgaruvchilari
    # all_events = []
    # position = 0
    # search_id = str(uuid.uuid4()) # Bitta sessiya ID si
    # has_more = True

    # print(f"--- SO'ROV BOSHLANDI: {start_time} dan {end_time} gacha ---")

    # try:
    #     while has_more:
    #         payload = {
    #             "AcsEventCond": {
    #                 "searchID": search_id,
    #                 "searchResultPosition": position, # Har safar o'zgaradi (0, 30, 60...)
    #                 "maxResults": 30, # Hikvision limiti shunaqa (30 ta)
    #                 "major": 0,
    #                 "minor": 0,
    #                 "startTime": start_time,
    #                 "endTime": end_time
    #             }
    #         }

    #         response = requests.post(
    #             url,
    #             json=payload,
    #             auth=HTTPDigestAuth(device_conf.username, device_conf.password),
    #             timeout=10
    #         )

    #         if response.status_code != 200:
    #             print(f"Xatolik ({response.status_code}): {response.text}")
    #             break

    #         data = response.json()
    #         events_wrapper = data.get('AcsEvent', {})
    #         total_matches = events_wrapper.get('totalMatches', 0)
    #         current_events = events_wrapper.get('InfoList', [])
            
    #         if not current_events:
    #             break
                
    #         # Topilganlarni umumiy ro'yxatga qo'shamiz
    #         all_events.extend(current_events)
            
    #         print(f"Fetched: {len(current_events)} ta (Jami yig'ildi: {len(all_events)} / {total_matches})")

    #         # Keyingi sahifaga o'tish kerakmi?
    #         if len(all_events) >= total_matches:
    #             has_more = False
    #         else:
    #             position += len(current_events) # Keyingi 30 talikni so'raymiz

    #     # --- LOGLAR YIG'ILDI, ENDI BAZAGA YOZAMIZ ---
    #     print(f"--- FINAL: Jami {len(all_events)} ta log qayta ishlanmoqda ---")
        
    #     if not all_events:
    #         messages.info(request, "Yangi ma'lumotlar yo'q.")
    #         return redirect('attendance_list')

    #     # Loglarni vaqt bo'yicha tartiblash
    #     all_events.sort(key=lambda x: x['time'])
        
    #     new_count = 0
    #     update_count = 0

    #     for event in all_events:
    #         emp_no = event.get('employeeNoString')
    #         time_str = event.get('time')
            
    #         if emp_no:
    #             try:
    #                 student = Student.objects.get(hikvision_id=emp_no)
    #                 log_dt = datetime.fromisoformat(time_str)
    #                 log_date = log_dt.date()
    #                 log_time = log_dt.time()

    #                 daily_record, created = DailyAttendance.objects.get_or_create(
    #                     student=student,
    #                     date=log_date
    #                 )
                    
    #                 parent = student.parent
    #                 chat_id = parent.telegram_id if (parent and parent.telegram_id) else None

    #                 if created:
    #                     daily_record.arrived_at = log_time
    #                     daily_record.save()
    #                     new_count += 1
    #                     # Telegram logikasi shu yerda...
    #                     if chat_id:
    #                          msg = f"✅ <b>Maktabga keldi</b>\n👤 {student.full_name}\n🕘 {log_time.strftime('%H:%M')}"
    #                          send_telegram_message(chat_id, msg)
    #                 else:
    #                     if daily_record.arrived_at and log_time > daily_record.arrived_at:
    #                         daily_record.left_at = log_time
    #                         daily_record.save()
    #                         update_count += 1

    #             except Student.DoesNotExist:
    #                 pass

    #     messages.success(request, f"Yangilandi! {new_count} ta keldi, {update_count} ta vaqt o'zgardi. (Jami log: {len(all_events)})")

    # except Exception as e:
    #     print(f"Xatolik: {e}")
    #     messages.error(request, f"Tizim xatoligi: {e}")

    # return redirect('attendance_list')


# Importlar o'sha-o'sha qoladi
from device.models import Terminal
from utils.hikvision_lib import HikvisionTerminal

def sync_to_terminal(request):
    # 1. Barcha AKTIV terminallarni olamiz
    terminals = Terminal.objects.filter(is_active=True)
    
    if not terminals.exists():
        messages.error(request, "Xatolik: Tizimda aktiv terminallar mavjud emas!")
        return redirect('student_list')

    # 2. Yuklanadigan o'quvchilarni aniqlash
    class_id = request.GET.get('class_id')
    
    if class_id:
        # Agar sinf tanlangan bo'lsa, shu sinfni majburan hamma terminalga qayta yozamiz
        students = Student.objects.filter(classroom_id=class_id)
    else:
        # Agar sinf tanlanmasa, faqat yangilarini olamiz
        students = Student.objects.filter(is_synced=False)

    if not students.exists():
        messages.info(request, "Yuklash uchun o'quvchilar topilmadi.")
        return redirect('student_list')

    total_success = 0
    total_errors = 0

    # 3. Har bir terminal uchun alohida ishga tushamiz
    for device in terminals:
        try:
            # Terminalga ulanish
            hik = HikvisionTerminal(device.ip_address, device.username, device.password, device.port)
            print(f"--- {device.name} ({device.ip_address}) ga yuklanmoqda... ---")
            
            for student in students:
                # A) User Info yaratish
                res_user = hik.add_user(student.hikvision_id, student.full_name)
                
                if res_user['success']:
                    # B) Rasm yuklash (faqat rasm bo'lsa)
                    if student.photo:
                        res_face = hik.set_user_face(student.hikvision_id, student.photo.path)
                        
                        if res_face['success']:
                            # Agar muvaffaqiyatli bo'lsa
                            student.is_synced = True
                            student.save()
                            total_success += 1
                        else:
                            print(f"[{device.name}] Rasm Xatosi ({student.full_name}): {res_face}")
                            total_errors += 1
                    else:
                        # Rasmsiz bo'lsa ham user yaratildi deb hisoblaymiz
                        student.is_synced = True
                        student.save()
                        total_success += 1
                else:
                    print(f"[{device.name}] User Xatosi ({student.full_name}): {res_user}")
                    total_errors += 1

        except Exception as e:
            messages.error(request, f"{device.name} ga ulanishda xatolik: {e}")

    # 4. Natija
    if total_success > 0:
        messages.success(request, f"Jarayon tugadi! (Muvaffaqiyatli urinishlar: {total_success})")
    
    if total_errors > 0:
        messages.warning(request, f"{total_errors} ta holatda xatolik bo'ldi. Terminal loglarini tekshiring.")

    return redirect('student_list')


from django.db.models import Count
# ... boshqa importlar ...
from .forms import StudentForm, ClassroomForm, TerminalForm # Yangi formalarni qo'shing

# --- 1. SINFLAR (CRUD) ---

def classroom_list(request):
    # Har bir sinfda nechta o'quvchi borligini sanab olamiz (annotate)
    classrooms = Classroom.objects.annotate(student_count=Count('students')).order_by('name')
    return render(request, 'core/classroom_list.html', {'classrooms': classrooms})

def classroom_create(request):
    if request.method == 'POST':
        form = ClassroomForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Yangi sinf qo'shildi!")
            return redirect('classroom_list')
    else:
        form = ClassroomForm()
    return render(request, 'core/classroom_form.html', {'form': form, 'title': "Sinf qo'shish"})

def classroom_edit(request, pk):
    room = get_object_or_404(Classroom, pk=pk)
    if request.method == 'POST':
        form = ClassroomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, "Sinf nomi o'zgartirildi!")
            return redirect('classroom_list')
    else:
        form = ClassroomForm(instance=room)
    return render(request, 'core/classroom_form.html', {'form': form, 'title': "Sinfni tahrirlash"})

def classroom_delete(request, pk):
    room = get_object_or_404(Classroom, pk=pk)
    # Agar sinfda o'quvchilar bo'lsa, o'chirish xavfli
    if room.students.exists():
        messages.error(request, "Bu sinfda o'quvchilar bor! Oldin ularni boshqa sinfga o'tkazing yoki o'chiring.")
    else:
        room.delete()
        messages.success(request, "Sinf o'chirildi!")
    return redirect('classroom_list')

# --- 2. SOZLAMALAR (SETTINGS) ---

# def settings_view(request):
#     # Bazadagi birinchi terminalni olamiz, agar yo'q bo'lsa None
#     terminal = Terminal.objects.first()
    
#     if request.method == 'POST':
#         # Agar terminal bo'lsa update qilamiz, yo'q bo'lsa yangi yaratamiz
#         if terminal:
#             form = TerminalForm(request.POST, instance=terminal)
#         else:
#             form = TerminalForm(request.POST)
            
#         if form.is_valid():
#             # Parol o'zgarmasa, eski parolni saqlab qolish logikasi kerak bo'lsa shu yerda yoziladi.
#             # Hozircha oddiy save:
#             form.save()
#             messages.success(request, "Sozlamalar saqlandi!")
#             return redirect('settings')
#     else:
#         form = TerminalForm(instance=terminal)
        
#     return render(request, 'core/settings.html', {'form': form})

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from django.http import HttpResponse

def export_attendance_excel(request):
    # 1. Filtrlarni olish (Xuddi attendance_list dagi kabi)
    date_str = request.GET.get('date')
    class_id = request.GET.get('class_id')

    if date_str:
        selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    else:
        selected_date = timezone.now().date()

    # Queryset
    queryset = DailyAttendance.objects.filter(date=selected_date).select_related('student', 'student__classroom')
    
    if class_id:
        queryset = queryset.filter(student__classroom_id=class_id)

    # 2. Excel Workbook yaratish
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Davomat - {selected_date}"

    # 3. Sarlavha (Header)
    headers = ['#', 'F.I.SH', 'Sinf', 'Kelgan vaqti', 'Ketgan vaqti', 'Holati']
    ws.append(headers)

    # Sarlavha dizayni (Qalin harf, O'rtada, Kulrang fon)
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
    
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # 4. Ma'lumotlarni yozish
    for index, log in enumerate(queryset, 1):
        arrived = log.arrived_at.strftime("%H:%M") if log.arrived_at else "-"
        left = log.left_at.strftime("%H:%M") if log.left_at else "-"
        
        row = [
            index,
            log.student.full_name,
            log.student.classroom.name,
            arrived,
            left,
            "Kelgan"
        ]
        ws.append(row)

    # 5. Ustun kengligini avtomatik to'g'irlash
    ws.column_dimensions['B'].width = 30 # Ism ustuni
    ws.column_dimensions['C'].width = 15 # Sinf
    ws.column_dimensions['D'].width = 15 # Vaqt
    ws.column_dimensions['E'].width = 15 # Vaqt

    # 6. Brauzerga fayl sifatida qaytarish
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=Davomat_{selected_date}.xlsx'
    wb.save(response)
    
    return response

# Importlar
from device.models import Terminal
from .forms import TerminalForm

# --- TERMINAL CRUD ---

def terminal_list(request):
    terminals = Terminal.objects.all()
    return render(request, 'core/terminal_list.html', {'terminals': terminals})

def terminal_create(request):
    if request.method == 'POST':
        form = TerminalForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Yangi terminal qo'shildi!")
            return redirect('terminal_list')
    else:
        form = TerminalForm()
    return render(request, 'core/terminal_form.html', {'form': form, 'title': "Terminal Qo'shish"})

def terminal_edit(request, pk):
    terminal = get_object_or_404(Terminal, pk=pk)
    if request.method == 'POST':
        form = TerminalForm(request.POST, instance=terminal)
        if form.is_valid():
            form.save()
            messages.success(request, "Terminal sozlamalari yangilandi!")
            return redirect('terminal_list')
    else:
        form = TerminalForm(instance=terminal)
    return render(request, 'core/terminal_form.html', {'form': form, 'title': "Terminalni Tahrirlash"})

def terminal_delete(request, pk):
    terminal = get_object_or_404(Terminal, pk=pk)
    terminal.delete()
    messages.warning(request, "Terminal o'chirildi!")
    return redirect('terminal_list')