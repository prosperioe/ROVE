from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.mail import send_mail
from .forms import UserRegisterForm, AppointmentForm, InquiryForm
from .models import Appointment, SaaSProject
from datetime import date
from django.http import JsonResponse

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created securely! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'scheduler/register.html', {'form': form})

@login_required
def appointment_list(request):
    appointments = Appointment.objects.filter(user=request.user)
    return render(request, 'scheduler/appointment_list.html', {'appointments': appointments})

@login_required
def appointment_create(request):
    if request.method == 'POST':
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry_type = form.cleaned_data['inquiry_type']
            subject = f"ROVE Inquiry: {inquiry_type}"
            message = (
                f"Name: {form.cleaned_data['name']}\n"
                f"Email: {form.cleaned_data['email']}\n"
                f"Inquiry Type: {inquiry_type}\n\n"
                f"Message:\n{form.cleaned_data['message']}"
            )
            recipient_email = getattr(settings, 'CONTACT_EMAIL', settings.DEFAULT_FROM_EMAIL)

            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=None,
                    recipient_list=[recipient_email],
                    fail_silently=False,
                )
            except Exception:
                messages.error(request, 'Your inquiry could not be sent. Please try again later.')
            else:
                messages.success(request, 'Your inquiry has been sent successfully.')
                return redirect('dashboard')
    else:
        form = InquiryForm()
    return render(request, 'scheduler/appointment_form.html', {
        'form': form,
        'title': 'Professional Inquiry',
        'submit_label': 'Send Inquiry',
        'cancel_url': 'dashboard',
    })

@login_required
def appointment_update(request, pk):
    # Secure fetch: only returns if the appointment belongs to the logged-in user
    appointment = get_object_or_404(Appointment, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            return redirect('appointment_list')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'scheduler/appointment_form.html', {'form': form, 'title': 'Edit Appointment'})

@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, user=request.user)
    if request.method == 'POST':
        appointment.delete()
        return redirect('appointment_list')
    return render(request, 'scheduler/appointment_confirm_delete.html', {'appointment': appointment})

@login_required
def dashboard(request):
    # Fetch all appointments for the logged-in user securely
    user_appointments = Appointment.objects.filter(user=request.user)
    saas_projects = SaaSProject.objects.all()
    
    # Calculate metrics
    total = user_appointments.count()
    pending = user_appointments.filter(status='Pending').count()
    confirmed = user_appointments.filter(status='Confirmed').count()
    
    # Get the next 5 upcoming appointments (from today onwards)
    upcoming = user_appointments.filter(date__gte=date.today()).order_by('date', 'start_time')[:5]
    
    context = {
        'total': total,
        'pending': pending,
        'confirmed': confirmed,
        'upcoming': upcoming,
        'saas_projects': saas_projects,
    }
    return render(request, 'scheduler/dashboard.html', context)

@login_required
def calendar_view(request):
    """Renders the interactive calendar page."""
    return render(request, 'scheduler/calendar.html')

@login_required
def appointment_json(request):
    """API endpoint providing event data to FullCalendar.js securely."""
    appointments = Appointment.objects.filter(user=request.user)
    events = []
    
    for appt in appointments:
        # Combine date and time into standard ISO 8601 strings
        start_datetime = f"{appt.date}T{appt.start_time.strftime('%H:%M:%S')}"
        end_datetime = f"{appt.date}T{appt.end_time.strftime('%H:%M:%S')}"
        
        # Color configuration based on confirmation status
        event_color = '#2ecc71' if appt.status == 'Confirmed' else '#f1c40f'
        
        events.append({
            'id': appt.pk,
            'title': f"{appt.client_name} ({getattr(appt, 'service_type', 'Appointment')})",
            'start': start_datetime,
            'end': end_datetime,
            'backgroundColor': event_color,
            'borderColor': event_color,
            'allDay': False
        })
        
    return JsonResponse(events, safe=False)
