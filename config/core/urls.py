from django.urls import path
from . import views
from .views import ParentCreateView

urlpatterns = [
    # Students
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_create, name='student_create'),
    path('students/edit/<int:pk>/', views.student_edit, name='student_edit'),
    path('students/delete/<int:pk>/', views.student_delete, name='student_delete'),
    path('students/sync/', views.sync_to_terminal, name='sync_to_terminal'),
    path('parents/add/', ParentCreateView.as_view(), name='parent_create'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),

    # Sinflar
    path('classrooms/', views.classroom_list, name='classroom_list'),
    path('classrooms/add/', views.classroom_create, name='classroom_create'),
    path('classrooms/edit/<int:pk>/', views.classroom_edit, name='classroom_edit'),
    path('classrooms/delete/<int:pk>/', views.classroom_delete, name='classroom_delete'),

    # Sozlamalar
    # path('settings/', views.settings_view, name='settings'),
    
    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/sync/', views.sync_attendance, name='sync_attendance'),
    path('attendance/export/', views.export_attendance_excel, name='export_attendance_excel'),

    # Terminallar
    path('terminals/', views.terminal_list, name='terminal_list'),
    path('terminals/add/', views.terminal_create, name='terminal_create'),
    path('terminals/edit/<int:pk>/', views.terminal_edit, name='terminal_edit'),
    path('terminals/delete/<int:pk>/', views.terminal_delete, name='terminal_delete'),

]

