from django.contrib.auth.models import AbstractUser
from django.db import models

class AcademicSession(models.Model):
    name = models.CharField(max_length=20)  # e.g., "2024/2025"

    def __str__(self):
        return self.name

class Semester(models.Model):
    name = models.CharField(max_length=20)  # e.g., "First Semester"

    def __str__(self):
        return self.name

class ClassRoom(models.Model):
    name = models.CharField(max_length=50)  # e.g., "SS1", "JSS3", "Year 1"

    def __str__(self):
        return self.name

class Student(AbstractUser):
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    registration_number = models.CharField(max_length=20, unique=True)
    class_room = models.ForeignKey(ClassRoom, on_delete=models.SET_NULL, null=True, blank=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    )
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)

    def __str__(self):
        return f"{self.username} - {self.registration_number}"

class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100)
    score = models.PositiveIntegerField()
    session = models.ForeignKey(AcademicSession, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.student.username} - {self.subject}: {self.score}"

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email})"

class Complain(models.Model):
    COMPLAIN_CHOICES = [
        ('incorrect_result', 'Incorrect Result'),
        ('missing_result', 'Missing Result'),
        ('profile_issue', 'Profile Issue'),
        ('other', 'Other'),
    ]
    student = models.ForeignKey('Student', on_delete=models.CASCADE)
    complain_type = models.CharField(max_length=30, choices=COMPLAIN_CHOICES)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.get_complain_type_display()}"

class ExamTimeTable(models.Model):
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE)
    session = models.ForeignKey(AcademicSession, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    file = models.FileField(upload_to='exam_timetables/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.class_room} - {self.session} - {self.semester}"
