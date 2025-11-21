from django import forms
from .models import Student, Classroom
from device.models import Terminal

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['full_name', 'classroom', 'hikvision_id', 'parent', 'photo']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masalan: Valiyev Ali'}),
            'classroom': forms.Select(attrs={'class': 'form-select'}),
            'hikvision_id': forms.TextInput(attrs={'class': 'form-control'}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }

    
class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masalan: 10-A'}),
        }

# class TerminalForm(forms.ModelForm):
#     class Meta:
#         model = Terminal
#         fields = ['ip_address', 'port', 'username', 'password']
#         widgets = {
#             'ip_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '192.168.1.64'}),
#             'port': forms.NumberInput(attrs={'class': 'form-control', 'value': 80}),
#             'username': forms.TextInput(attrs={'class': 'form-control'}),
#             'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Yangi parol...'}), # Parol yashirin bo'ladi
#         }
#         labels = {
#             'ip_address': 'IP Manzil',
#             'port': 'Port (Odatda 80)',
#             'username': 'Login',
#             'password': 'Password'
#         }

class TerminalForm(forms.ModelForm):
    class Meta:
        model = Terminal
        fields = ['name', 'ip_address', 'port', 'username', 'password', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masalan: Kirish #1'}),
            'ip_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '192.168.1.64'}),
            'port': forms.NumberInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'password': forms.TextInput(attrs={'class': 'form-control'}), # Parolni ko'rinadigan qildim, o'zgartirish oson bo'lishi uchun
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }