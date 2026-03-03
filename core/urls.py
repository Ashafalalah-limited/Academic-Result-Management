# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.student_login, name='login'),
    path('logout/', views.student_logout, name='logout'),
    path('dashboard/', views.student_dashboard, name='dashboard'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('', views.home, name='home'),
    path('remove-profile-picture/', views.remove_profile_picture, name='remove_profile_picture'),
    path('contact/', views.contact, name='contact'),
    path('complain/', views.complain, name='complain'),
    path('download-result/pdf/', views.download_result_pdf, name='download_result_pdf'),
    path('download-result/word/', views.download_result_word, name='download_result_word'),
    path('exam-timetable/', views.download_exam_timetable, name='download_exam_timetable'),

]
