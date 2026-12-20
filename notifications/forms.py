from django import forms
from .models import Notification
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = [
            'notification_info',
            'date',
            'time',
            'valid',
            'contact_person_name',
            'cell',
            'email',
            'image',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
            'notification_info': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'valid':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'
class RegisterForm(UserCreationForm):
    ROLE_CHOICES = [
        ('Students', 'Student (Read-Only Access)'),
        ('Teachers', 'Teacher (Can Publish & Manage Own Notices)'),
    ]
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'role']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['class'] = 'form-control'
        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].widget.attrs['class'] = 'form-control'                