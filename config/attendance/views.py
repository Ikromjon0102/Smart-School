from django.shortcuts import render
from django.db.models import Count
from attendance.models import DailyAttendance
from core.models import Student
from django.utils import timezone

def dashboard(request):
    today = timezone.now().date()
    
    # Bugungi kelganlar soni
    present_count = DailyAttendance.objects.filter(date=today).count()
    
    # Jami o'quvchilar
    total_students = Student.objects.count()
    
    context = {
        "present": present_count,
        "absent": total_students - present_count,
        "total": total_students
    }
    return render(request, 'dashboard.html', context)