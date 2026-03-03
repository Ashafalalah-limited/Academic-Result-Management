from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Student, Result, AcademicSession, Semester, ClassRoom, ContactMessage, Complain, ExamTimeTable

class StudentAdmin(UserAdmin):
    model = Student
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': (
            'registration_number', 'class_room', 'profile_picture',
            'phone_number', 'date_of_birth', 'gender'
        )}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'registration_number', 'password1', 'password2',
                'class_room', 'profile_picture', 'email', 'first_name', 'last_name',
                'phone_number', 'date_of_birth', 'gender'
            ),
        }),
    )
    list_display = ['username', 'registration_number', 'class_room', 'phone_number', 'gender']

admin.site.register(Student, StudentAdmin)
admin.site.register(Result)
admin.site.register(AcademicSession)
admin.site.register(Semester)
admin.site.register(ClassRoom)
admin.site.register(ContactMessage)
admin.site.register(Complain)
admin.site.register(ExamTimeTable)
