# Create a new file: c:\Users\Ashafalalah\Desktop\academic_system\core\forms.py
from django import forms
from .models import Student, Complain

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['profile_picture', 'phone_number', 'email']
        widgets = {
            'profile_picture': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hide the "clear" checkbox and filename
        self.fields['profile_picture'].widget.initial_text = ''
        self.fields['profile_picture'].widget.clear_checkbox_label = ''

class ComplainForm(forms.ModelForm):
    class Meta:
        model = Complain
        fields = ['complain_type', 'message']
        widgets = {
            'complain_type': forms.Select(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }