# core/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import StudentProfileForm, ComplainForm
from .models import Result, ContactMessage, ExamTimeTable
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.http import JsonResponse, HttpResponse
from django.core.mail import send_mail
from django.conf import settings
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from docx import Document
from io import BytesIO
from django.db import models

def student_login(request):
    error = None
    if request.method == 'POST':
        identifier = request.POST['username']
        password = request.POST['password']
        from .models import Student
        try:
            # Try to find user by username first, then registration_number
            user_obj = Student.objects.get(username=identifier)
        except Student.DoesNotExist:
            try:
                user_obj = Student.objects.get(registration_number=identifier)
            except Student.DoesNotExist:
                user_obj = None

        if user_obj is not None:
            from django.contrib.auth import authenticate
            user = authenticate(request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
        error = 'Invalid username/registration number or password.'
    return render(request, 'core/login.html', {'error': error})

@login_required
def student_dashboard(request):
    student = request.user
    results = Result.objects.filter(student=student)
    total_score = results.aggregate(total=models.Sum('score'))['total'] or 0
    return render(request, 'core/dashboard.html', {
        'student': student,
        'results': results,
        'total_score': total_score,
    })

@login_required
def student_logout(request):
    logout(request)
    return redirect('login')

@login_required
def edit_profile(request):
    student = request.user
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = StudentProfileForm(instance=student)
    return render(request, 'core/edit_profile.html', {'form': form})

@login_required
def change_password(request):
    error = None
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important!
            return redirect('dashboard')
        else:
            error = 'Incorrect current password or invalid new password.'
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'core/change_password.html', {'form': form, 'error': error})

@login_required
def remove_profile_picture(request):
    if request.method == "POST":
        user = request.user
        user.profile_picture.delete(save=False)
        user.profile_picture = None
        user.save()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=400)

def home(request):
    return render(request, 'core/home.html')

def contact(request):
    message_sent = False
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        # Save to database
        ContactMessage.objects.create(name=name, email=email, message=message)
        # Optionally send email as before...
        message_sent = True
    return render(request, 'core/contact.html', {'message_sent': message_sent})

@login_required
def complain(request):
    if request.method == 'POST':
        form = ComplainForm(request.POST)
        if form.is_valid():
            complain = form.save(commit=False)
            complain.student = request.user
            complain.save()
            return render(request, 'core/complain_success.html')
    else:
        form = ComplainForm()
    return render(request, 'core/complain.html', {'form': form})

@login_required
def download_result_pdf(request):
    student = request.user
    results = Result.objects.filter(student=student)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{student.username}_result.pdf"'

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    y = height - 50
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "Academic Result")
    y -= 30
    p.setFont("Helvetica", 12)
    p.drawString(50, y, f"Name: {student.first_name} {student.last_name}")
    y -= 20
    p.drawString(50, y, f"Registration Number: {student.registration_number}")
    y -= 20
    p.drawString(50, y, f"Class: {student.class_room}")
    y -= 20

    p.drawString(50, y, "Results:")
    y -= 20
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Subject")
    p.drawString(200, y, "Score")
    p.drawString(270, y, "Session")
    p.drawString(350, y, "Semester")
    y -= 15
    p.setFont("Helvetica", 12)
    for result in results:
        if y < 50:
            p.showPage()
            y = height - 50
        p.drawString(50, y, result.subject)
        p.drawString(200, y, str(result.score))
        p.drawString(270, y, str(result.session))
        p.drawString(350, y, str(result.semester))
        y -= 15

    p.save()
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

@login_required
def download_result_word(request):
    student = request.user
    results = Result.objects.filter(student=student)
    document = Document()
    document.add_heading('Academic Result', 0)
    document.add_paragraph(f"Name: {student.first_name} {student.last_name}")
    document.add_paragraph(f"Registration Number: {student.registration_number}")
    document.add_paragraph(f"Class: {student.class_room}")

    table = document.add_table(rows=1, cols=5)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Subject'
    hdr_cells[1].text = 'Score'
    hdr_cells[2].text = 'Session'
    hdr_cells[3].text = 'Semester'
    hdr_cells[4].text = 'Class'

    for result in results:
        row_cells = table.add_row().cells
        row_cells[0].text = result.subject
        row_cells[1].text = str(result.score)
        row_cells[2].text = str(result.session)
        row_cells[3].text = str(result.semester)
        row_cells[4].text = str(result.class_room)

    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )
    response['Content-Disposition'] = f'attachment; filename="{student.username}_result.docx"'
    return response

@login_required
def download_exam_timetable(request):
    student = request.user
    timetable = ExamTimeTable.objects.filter(
        class_room=student.class_room
    ).order_by('-uploaded_at').first()
    subjects = []
    if timetable and hasattr(timetable, 'subjects'):
        subjects = [s.strip() for s in timetable.subjects.split(',')]
    return render(request, 'core/exam_timetable.html', {'timetable': timetable, 'subjects': subjects})