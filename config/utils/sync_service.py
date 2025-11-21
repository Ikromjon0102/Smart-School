import requests
from requests.auth import HTTPDigestAuth
import json
import uuid
import random
from datetime import datetime
from django.utils import timezone
from core.models import Student
from attendance.models import DailyAttendance
from device.models import Terminal
from utils.telegram_utils import send_telegram_message

def run_attendance_sync():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🔄 Avto-sinxronizatsiya boshlandi...")
    
    try:
        terminals = Terminal.objects.filter(is_active=True)
    except:
        terminals = Terminal.objects.all()
    
    if not terminals.exists():
        print("⚠️ Aktiv terminallar topilmadi.")
        return

    for device in terminals:
        device_name = getattr(device, 'name', device.ip_address)
        print(f"📡 Ulanilmoqda: {device_name} ({device.ip_address})...")

        try:
            # --- VAQTLARNI TAYYORLASH ---
            now = timezone.localtime(timezone.now())
            
            # 1. Oddiy Format (Kirish1 uchun) -> 2025-11-21T17:30:00
            time_simple_start = now.replace(hour=0, minute=0, second=0).strftime("%Y-%m-%dT%H:%M:%S")
            time_simple_end = now.strftime("%Y-%m-%dT%H:%M:%S")

            # 2. Timezone Format (Kirish2 uchun) -> 2025-11-21T17:30:00+05:00
            tz_offset = "+05:00"
            time_tz_start = f"{time_simple_start}{tz_offset}"
            time_tz_end = f"{time_simple_end}{tz_offset}"

            url = f"http://{device.ip_address}:{device.port}/ISAPI/AccessControl/AcsEvent?format=json"
            headers = {'Content-Type': 'application/json'}
            auth = HTTPDigestAuth(device.username, device.password)
            rand_id = str(random.randint(1000, 99999))

            all_events = []
            position = 0
            has_more = True
            working_strategy_idx = -1 # Qaysi biri ishlaganini bilish uchun

            while has_more:
                # --- STRATEGIYALAR RO'YXATI ---
                strategies = [
                    # 0-index: ODDIY VAQT + MAJOR (Kirish1 Style - Eng ehtimoliy)
                    {
                        "AcsEventCond": {
                            "searchID": rand_id,
                            "searchResultPosition": position,
                            "maxResults": 30,
                            "major": 0,
                            "minor": 0,
                            "startTime": time_simple_start, 
                            "endTime": time_simple_end
                        }
                    },
                    # 1-index: TIMEZONE + MAJOR (Kirish2 Style - Yangi terminallar)
                    {
                        "AcsEventCond": {
                            "searchID": rand_id,
                            "searchResultPosition": position,
                            "maxResults": 30,
                            "major": 0,
                            "minor": 0,
                            "startTime": time_tz_start,
                            "endTime": time_tz_end
                        }
                    },
                    # 2-index: ODDIY VAQT (Major yo'q)
                    {
                        "AcsEventCond": {
                            "searchID": rand_id,
                            "searchResultPosition": position,
                            "maxResults": 30,
                            "startTime": time_simple_start,
                            "endTime": time_simple_end
                        }
                    },
                    # 3-index: TIMEZONE (Major yo'q)
                    {
                        "AcsEventCond": {
                            "searchID": rand_id,
                            "searchResultPosition": position,
                            "maxResults": 30,
                            "startTime": time_tz_start,
                            "endTime": time_tz_end
                        }
                    }
                ]

                # Agar biz allaqachon to'g'ri yo'lni topgan bo'lsak, faqat o'shani ishlatamiz
                if working_strategy_idx != -1:
                    payloads_to_try = [strategies[working_strategy_idx]]
                else:
                    payloads_to_try = strategies

                response = None
                success = False
                
                for idx, payload in enumerate(payloads_to_try):
                    # Agar biz oldin topgan bo'lsak, indeksni saqlab qolamiz, aks holda loop indeksi
                    current_idx = working_strategy_idx if working_strategy_idx != -1 else idx
                    
                    # Pozitsiyani yangilaymiz (chunki pagination bor)
                    payload["AcsEventCond"]["searchResultPosition"] = position
                    
                    try:
                        response = requests.post(url, json=payload, headers=headers, auth=auth, timeout=8)
                        
                        if response.status_code == 200:
                            if working_strategy_idx == -1:
                                # print(f"   🔑 {device_name}: {current_idx}-usul ishladi.")
                                working_strategy_idx = current_idx # Kalit topildi!
                            success = True
                            break 
                    except:
                        continue # Keyingi strategiyaga o'tamiz

                if not success:
                    if response:
                         print(f"❌ Xatolik [{device_name}]: Status {response.status_code}")
                    else:
                        print(f"❌ Ulanib bo'lmadi [{device_name}]")
                    break

                # --- JAVOBNI PARSING QILISH ---
                try:
                    data = response.json()
                    events_wrapper = data.get('AcsEvent', {})
                    total_matches = events_wrapper.get('totalMatches', 0)
                    current_events = events_wrapper.get('InfoList', [])
                except:
                    print(f"❌ JSON Xato [{device_name}]")
                    break
                
                if not current_events:
                    break
                    
                all_events.extend(current_events)
                
                if len(all_events) >= total_matches:
                    has_more = False
                else:
                    position += len(current_events)

            # --- BAZAGA YOZISH ---
            if all_events:
                all_events.sort(key=lambda x: x['time'])
                new_c = 0
                upd_c = 0

                for event in all_events:
                    emp_no = event.get('employeeNoString')
                    time_str = event.get('time')
                    
                    if emp_no:
                        try:
                            student = Student.objects.get(hikvision_id=emp_no)
                            log_dt = datetime.fromisoformat(time_str)
                            log_date = log_dt.date()
                            log_time = log_dt.time()

                            daily_rec, created = DailyAttendance.objects.get_or_create(
                                student=student, date=log_date
                            )
                            
                            parent = student.parent
                            chat_id = parent.telegram_id if (parent and parent.telegram_id) else None

                            if created:
                                daily_rec.arrived_at = log_time
                                daily_rec.save()
                                new_c += 1
                                if chat_id:
                                    msg = f"✅ <b>Maktabga keldi</b>\n👤 {student.full_name}\n🕘 {log_time.strftime('%H:%M')}\n📍 {device_name}"
                                    send_telegram_message(chat_id, msg)
                            else:
                                if daily_rec.arrived_at and log_time > daily_rec.arrived_at:
                                    daily_rec.left_at = log_time
                                    daily_rec.save()
                                    upd_c += 1

                        except Student.DoesNotExist:
                            pass
                print(f"✅ {device_name}: {new_c} ta yangi, {upd_c} ta yangilandi. (Jami: {len(all_events)})")
            else:
                print(f"ℹ️ {device_name}: Loglar yo'q.")

        except Exception as e:
            print(f"⚠️ Xatolik [{device_name}]: {e}")

    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🏁 Sinxronizatsiya tugadi.\n")