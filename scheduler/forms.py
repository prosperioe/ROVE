from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Appointment

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email']


class InquiryForm(forms.Form):
    INQUIRY_TYPE_CHOICES = [
        ('Collaborate on a project', 'Collaborate on a project'),
        ('Invest in my software', 'Invest in my software'),
        ('Buy a software license', 'Buy a software license'),
        ('Ask for technical help', 'Ask for technical help'),
        ('Hire me for contract work', 'Hire me for contract work'),
    ]

    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    inquiry_type = forms.ChoiceField(choices=INQUIRY_TYPE_CHOICES)
    message = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 6}),
        label='Detailed message'
    )


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['client_name', 'client_email', 'date', 'start_time', 'end_time', 'status', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
