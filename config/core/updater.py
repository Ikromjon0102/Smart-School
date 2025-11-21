from apscheduler.schedulers.background import BackgroundScheduler
from utils.sync_service import run_attendance_sync

def start():
    scheduler = BackgroundScheduler()
    # Har 2 daqiqada ishlaydi (minutes=2). Xohlasangiz 5 qiling.
    scheduler.add_job(run_attendance_sync, "interval", minutes=2)
    scheduler.start()
    