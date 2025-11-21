# from django.core.management.base import BaseCommand
# from django.utils import timezone
# from datetime import datetime, timedelta
# from core.models import Student
# from attendance.models import DailyAttendance  # <--- Yangi model
# from device.models import Terminal
# from utils.hikvision_lib import HikvisionTerminal

# class Command(BaseCommand):
#     help = 'Terminaldan loglarni aqlli sinxronizatsiya qilish (First In - Last Out)'

#     def handle(self, *args, **kwargs):
#         device_conf = Terminal.objects.first()
#         if not device_conf:
#             self.stdout.write("Terminal sozlanmagan!")
#             return

#         hik = HikvisionTerminal(device_conf.ip_address, device_conf.username, device_conf.password)
        
#         # Vaqt oralig'i: Bugun 00:00 dan Hozirgacha
#         # (Agar kechagi loglar qolib ketgan bo'lsa, start_time ni o'zgartirish kerak)
#         now = timezone.now()
#         start_time = now.replace(hour=0, minute=0, second=0)
#         end_time = now

#         # Hikvisionga so'rov
#         response = hik.get_event_logs(
#             start_time.strftime("%Y-%m-%dT%H:%M:%S"), 
#             end_time.strftime("%Y-%m-%dT%H:%M:%S")
#         )

#         if not response['success']:
#             self.stdout.write(f"Xatolik: {response}")
#             return

#         events = response['data'].get('AcsEvent', {}).get('InfoList', [])
#         if not events:
#             self.stdout.write("Yangi loglar yo'q.")
#             return

#         count_created = 0
#         count_updated = 0

#         # Eventlarni vaqt bo'yicha saralaymiz (eski logdan yangisiga qarab)
#         events.sort(key=lambda x: x['time'])

#         for event in events:
#             emp_no = event.get('employeeNoString')
#             time_str = event.get('time') # 2025-11-20T08:00:00+05:00
            
#             if emp_no:
#                 try:
#                     student = Student.objects.get(hikvision_id=emp_no)
#                     log_dt = datetime.fromisoformat(time_str)
#                     log_date = log_dt.date()
#                     log_time = log_dt.time()

#                     # 1. Shu student uchun shu kungi zapisni olamiz yoki yaratamiz
#                     daily_record, created = DailyAttendance.objects.get_or_create(
#                         student=student,
#                         date=log_date
#                     )

#                     if created:
#                         # Agar yangi bo'lsa -> Bu KELGAN vaqti (First Input)
#                         daily_record.arrived_at = log_time
#                         daily_record.save()
#                         count_created += 1
                        
#                         # Telegram xabar (Keldi)
#                         # send_telegram(student, f"Keldi: {log_time}") 
                        
#                     else:
#                         # Agar oldin bor bo'lsa -> Bu KETGAN vaqti bo'lishi mumkin (Last Output)
#                         # Faqat kelgan vaqtdan kamida 1 daqiqa o'tgan bo'lsa yangilaymiz
#                         # (Yuzni 2 marta ketma-ket bosganda xatolik bo'lmasligi uchun)
#                         if log_time > daily_record.arrived_at:
#                             daily_record.left_at = log_time
#                             daily_record.save()
#                             count_updated += 1
                
#                 except Student.DoesNotExist:
#                     pass

#         self.stdout.write(self.style.SUCCESS(f"Natija: {count_created} ta keldi, {count_updated} ta yangilandi (ketish vaqti)."))


from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime
from core.models import Student
from attendance.models import DailyAttendance
from device.models import Terminal
from utils.hikvision_lib import HikvisionTerminal
import json

class Command(BaseCommand):
    help = 'Debug: Bugungi barcha loglarni majburan olish'

    def handle(self, *args, **kwargs):
        device_conf = Terminal.objects.first()
        if not device_conf:
            self.stdout.write("Terminal sozlanmagan!")
            return

        hik = HikvisionTerminal(device_conf.ip_address, device_conf.username, device_conf.password)
        
        # 1. VAQTNI QATTIQ BELGILAYMIZ (Bugun 00:00 dan hozirgacha)
        # last_sync ni ignor qilamiz!
        now = timezone.now()
        start_time_str = now.strftime("%Y-%m-%dT00:00:00") # Masalan: 2025-11-20T00:00:00
        end_time_str = now.strftime("%Y-%m-%dT23:59:59")

        print(f"--- SO'ROV YUBORILMOQDA ---")
        print(f"Vaqt oralig'i: {start_time_str} dan {end_time_str} gacha")

        # 2. So'rov yuborish
        response = hik.get_event_logs(start_time_str, end_time_str)

        # 3. XOM JAVOBNI KO'RAMIZ (Eng muhim joyi)
        if not response['success']:
            print("API Xatolik:", response)
            return

        # Javobni chiroyli qilib print qilamiz
        data = response['data']
        # print(json.dumps(data, indent=4))  # Agar juda ko'p yozuv chiqsa, buni o'chirib turing

        events = data.get('AcsEvent', {}).get('InfoList', [])
        
        if not events:
            print("JAVOB KELDI, LEKIN LOGLAR BO'SH (List empty).")
            # Agar bu chiqsa, demak Hikvision filtrlayapti yoki major/minor type noto'g'ri
            print(f"Jami topilganlar soni: {data.get('AcsEvent', {}).get('totalMatches', 0)}")
            return

        print(f"--- LOGLAR TOPILDI: {len(events)} ta ---")

        count_created = 0
        count_updated = 0

        # Eventlarni vaqt bo'yicha saralaymiz
        events.sort(key=lambda x: x['time'])

        for event in events:
            emp_no = event.get('employeeNoString')
            time_str = event.get('time')
            minor_type = event.get('minor') # Event turi (75 = Access Granted)

            print(f"Log: ID={emp_no}, Time={time_str}, Type={minor_type}")
            
            if emp_no:
                try:
                    # ID orqali studentni topish (String vs Integer farqiga e'tibor bering)
                    # Sizda IDlar: "1", "7005", "7006". Bazada ham shunday bo'lishi kerak.
                    student = Student.objects.filter(hikvision_id=emp_no).first()
                    
                    if student:
                        log_dt = datetime.fromisoformat(time_str)
                        log_date = log_dt.date()
                        log_time = log_dt.time()

                        daily_record, created = DailyAttendance.objects.get_or_create(
                            student=student,
                            date=log_date
                        )

                        if created:
                            daily_record.arrived_at = log_time
                            daily_record.save()
                            count_created += 1
                            print(f"  -> YANGI KELDI: {student.full_name}")
                        else:
                            # Faqat vaqt farqi bo'lsa yangilaymiz
                            if daily_record.arrived_at and log_time > daily_record.arrived_at:
                                daily_record.left_at = log_time
                                daily_record.save()
                                count_updated += 1
                                print(f"  -> YANGILANDI (KETDI): {student.full_name}")
                    else:
                        print(f"  -> Student bazada topilmadi (ID: {emp_no})")
                
                except Exception as e:
                    print(f"  -> Xatolik: {e}")

        print(f"\nNATIJA: {count_created} ta yangi, {count_updated} ta yangilandi.")