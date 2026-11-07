from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.timezone import localtime
from django.http import HttpResponse
from django.conf import settings
import csv
import io
import requests as http_requests

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from .models import (
    UserProfile, Donor, Hospital, BloodRequest,
    DonationHistory, Notification, BLOOD_GROUP_CHOICES
)
from .forms import (
    UserRegistrationForm, DonorProfileForm, HospitalProfileForm,
    BloodRequestForm, DonorSearchForm, DonationHistoryForm, UserUpdateForm
)


# ─────────────────────── SMS Helper ───────────────────────

def send_sms(phone_number, message):
    """Send SMS via Termii API"""
    try:
        # Clean and format phone number
        phone = phone_number.strip().replace(' ', '').replace('-', '')
        if phone.startswith('0'):
            phone = '234' + phone[1:]
        elif phone.startswith('+'):
            phone = phone[1:]

        # Check if test mode is on
        test_mode = getattr(settings, 'TERMII_TEST_MODE', True)

        if test_mode:
            print("=" * 55)
            print("📱 SMS TEST MODE — Message NOT sent to real phone")
            print(f"To: {phone}")
            print(f"Message:\n{message}")
            print("=" * 55)
            return True

        # Live mode — send real SMS via Termii
        payload = {
            "to": phone,
            "from": settings.TERMII_SENDER_ID,
            "sms": message,
            "type": "plain",
            "channel": "generic",
            "api_key": settings.TERMII_API_KEY,
        }

        response = http_requests.post(
            settings.TERMII_BASE_URL,
            json=payload,
            timeout=10
        )

        if response.status_code == 200:
            print(f"✅ SMS sent successfully to {phone}")
            return True
        else:
            print(f"❌ SMS failed: {response.text}")
            return False

    except Exception as e:
        print(f"❌ SMS error: {e}")
        return False


# ─────────────────────── Notification Helper ───────────────────────

def send_notification(recipient, title, message, ntype='info', related_request=None):
    Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=ntype,
        related_request=related_request
    )


# ─────────────────────── Blood Group Compatibility ───────────────────────

def get_compatible_blood_groups(blood_group):
    compatibility = {
        'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
        'O+': ['O+', 'A+', 'B+', 'AB+'],
        'A-': ['A-', 'A+', 'AB-', 'AB+'],
        'A+': ['A+', 'AB+'],
        'B-': ['B-', 'B+', 'AB-', 'AB+'],
        'B+': ['B+', 'AB+'],
        'AB-': ['AB-', 'AB+'],
        'AB+': ['AB+'],
    }
    return compatibility.get(blood_group, [blood_group])


# ─────────────────────── PDF Helpers ───────────────────────

def get_pdf_styles():
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=18,
        textColor=colors.HexColor('#c0392b'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#666666'),
        spaceAfter=4,
        alignment=TA_CENTER,
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#922b21'),
        spaceBefore=12,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#333333'),
    )
    return title_style, subtitle_style, heading_style, normal_style


def build_pdf_header(elements, title, subtitle):
    title_style, subtitle_style, heading_style, normal_style = get_pdf_styles()
    elements.append(Paragraph("BloodLink Kankia", title_style))
    elements.append(Paragraph("Smart Blood Donation Management System", subtitle_style))
    elements.append(Paragraph("Kankia Local Government Area, Katsina State", subtitle_style))
    elements.append(Spacer(1, 0.3 * cm))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#c0392b')))
    elements.append(Spacer(1, 0.3 * cm))
    elements.append(Paragraph(title, title_style))
    elements.append(Paragraph(subtitle, subtitle_style))
    elements.append(Paragraph(
        f"Generated: {localtime(timezone.now()).strftime('%d %B %Y, %I:%M %p')}",
        subtitle_style
    ))
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#dddddd')))
    elements.append(Spacer(1, 0.5 * cm))
    return elements


# ─────────────────────── Public Views ───────────────────────

def home(request):
    stats = {
        'total_donors': Donor.objects.filter(is_available=True).count(),
        'total_requests': BloodRequest.objects.count(),
        'fulfilled': BloodRequest.objects.filter(status='fulfilled').count(),
        'hospitals': Hospital.objects.filter(is_verified=True).count(),
    }
    recent_requests = BloodRequest.objects.filter(
        status='pending', urgency__in=['urgent', 'emergency']
    ).order_by('-created_at')[:5]
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    return render(request, 'core/home.html', {
        'stats': stats,
        'recent_requests': recent_requests,
        'blood_groups': blood_groups,
    })


def about(request):
    return render(request, 'core/about.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data['role']
            UserProfile.objects.create(user=user, role=role)
            login(request, user)
            messages.success(request, f'Account created! Please complete your {role} profile.')
            if role == 'donor':
                return redirect('donor_profile_setup')
            else:
                return redirect('hospital_profile_setup')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ─────────────────────── Dashboard Router ───────────────────────

@login_required
def dashboard(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=request.user, role='donor')
        return redirect('donor_dashboard')

    if request.user.is_superuser or profile.role == 'admin':
        return redirect('admin_dashboard')
    elif profile.role == 'donor':
        return redirect('donor_dashboard')
    else:
        return redirect('hospital_dashboard')


# ─────────────────────── Donor Views ───────────────────────

@login_required
def donor_profile_setup(request):
    if request.method == 'POST':
        form = DonorProfileForm(request.POST)
        if form.is_valid():
            donor = form.save(commit=False)
            donor.user = request.user
            donor.save()
            messages.success(request, 'Donor profile created successfully!')
            return redirect('donor_dashboard')
    else:
        form = DonorProfileForm()
    return render(request, 'donor/profile_setup.html', {'form': form, 'title': 'Setup Donor Profile'})


@login_required
def donor_dashboard(request):
    try:
        donor = request.user.donor_profile
    except Donor.DoesNotExist:
        messages.warning(request, 'Please complete your donor profile first.')
        return redirect('donor_profile_setup')

    notifications = Notification.objects.filter(recipient=request.user, is_read=False)[:5]
    history = DonationHistory.objects.filter(donor=donor).order_by('-donation_date')[:5]
    assigned = BloodRequest.objects.filter(assigned_donor=donor, status='accepted')

    context = {
        'donor': donor,
        'notifications': notifications,
        'history': history,
        'assigned_requests': assigned,
        'can_donate': donor.can_donate(),
    }
    return render(request, 'donor/dashboard.html', context)


@login_required
def edit_donor_profile(request):
    donor = get_object_or_404(Donor, user=request.user)
    u_form = UserUpdateForm(instance=request.user)
    d_form = DonorProfileForm(instance=donor)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        d_form = DonorProfileForm(request.POST, instance=donor)
        if u_form.is_valid() and d_form.is_valid():
            u_form.save()
            d_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('donor_dashboard')

    return render(request, 'donor/edit_profile.html', {'u_form': u_form, 'd_form': d_form})


@login_required
def donor_history(request):
    donor = get_object_or_404(Donor, user=request.user)
    history = DonationHistory.objects.filter(donor=donor)
    return render(request, 'donor/history.html', {'history': history, 'donor': donor})


@login_required
def add_donation_record(request):
    donor = get_object_or_404(Donor, user=request.user)
    if request.method == 'POST':
        form = DonationHistoryForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.donor = donor
            record.save()
            donor.total_donations += 1
            donor.last_donation_date = record.donation_date
            donor.save()
            messages.success(request, 'Donation record added!')
            return redirect('donor_history')
    else:
        form = DonationHistoryForm()
    return render(request, 'donor/add_donation.html', {'form': form})


# ─────────────────────── Hospital Views ───────────────────────

@login_required
def hospital_profile_setup(request):
    if request.method == 'POST':
        form = HospitalProfileForm(request.POST)
        if form.is_valid():
            hospital = form.save(commit=False)
            hospital.user = request.user
            hospital.save()
            messages.success(request, 'Hospital profile created!')
            return redirect('hospital_dashboard')
    else:
        form = HospitalProfileForm()
    return render(request, 'hospital/profile_setup.html', {'form': form})


@login_required
def hospital_dashboard(request):
    my_requests = BloodRequest.objects.filter(requester=request.user)
    pending = my_requests.filter(status='pending').count()
    fulfilled = my_requests.filter(status='fulfilled').count()
    notifications = Notification.objects.filter(recipient=request.user, is_read=False)[:5]

    try:
        hospital = request.user.hospital_profile
    except Hospital.DoesNotExist:
        hospital = None

    context = {
        'requests': my_requests[:10],
        'pending': pending,
        'fulfilled': fulfilled,
        'notifications': notifications,
        'hospital': hospital,
    }
    return render(request, 'hospital/dashboard.html', context)


@login_required
def create_blood_request(request):
    if request.method == 'POST':
        form = BloodRequestForm(request.POST)
        if not form.is_valid():
            return render(request, 'hospital/create_request.html', {'form': form})

        blood_req = form.save(commit=False)
        blood_req.requester = request.user
        blood_req.save()

        # Find compatible, available donors
        compatible = get_compatible_blood_groups(blood_req.blood_group)
        donors = Donor.objects.filter(
            blood_group__in=compatible,
            is_available=True
        )

        if blood_req.ward:
            nearby = donors.filter(ward=blood_req.ward)
            notify_list = list(nearby) if nearby.exists() else list(donors[:10])
        else:
            notify_list = list(donors[:10])

        # Remove duplicate donors from the list
        seen = set()
        unique_notify_list = []
        for donor in notify_list:
            if donor.pk not in seen:
                seen.add(donor.pk)
                unique_notify_list.append(donor)
        notify_list = unique_notify_list

        urgency_label = blood_req.urgency.upper()

        for donor in notify_list:
            # Always send in-app notification
            send_notification(
                donor.user,
                f'[{urgency_label}] Blood Needed: {blood_req.blood_group}',
                f'Patient {blood_req.patient_name} at {blood_req.hospital_name} '
                f'needs {blood_req.blood_group} blood. Ward: {blood_req.ward}. '
                f'Contact: {blood_req.contact_phone}',
                'urgent' if blood_req.urgency in ['urgent', 'emergency'] else 'info',
                related_request=blood_req
            )

            # Send SMS only for urgent and emergency requests
            if blood_req.urgency in ['urgent', 'emergency']:
                sms_message = (
                    f"[BLOODLINK KANKIA - {urgency_label}]\n"
                    f"Blood Needed: {blood_req.blood_group} ({blood_req.units_needed} unit/s)\n"
                    f"Patient: {blood_req.patient_name}\n"
                    f"Hospital: {blood_req.hospital_name}\n"
                    f"Ward: {blood_req.ward}\n"
                    f"Contact: {blood_req.contact_phone}\n"
                    f"Login to respond: bloodlink.com/login"
                )
                send_sms(donor.phone, sms_message)

        messages.success(request, 'Blood request submitted! Matching donors have been notified.')
        return redirect('hospital_dashboard')

    else:
        form = BloodRequestForm()

    return render(request, 'hospital/create_request.html', {'form': form})

@login_required
def request_detail(request, pk):
    blood_request = get_object_or_404(BloodRequest, pk=pk)
    compatible_donors = Donor.objects.filter(
        blood_group__in=get_compatible_blood_groups(blood_request.blood_group),
        is_available=True
    ).order_by(
        '-ward' if blood_request.ward else 'id'
    )
    return render(request, 'hospital/request_detail.html', {
        'request': blood_request,
        'compatible_donors': compatible_donors,
    })


@login_required
def accept_request(request, pk):
    blood_request = get_object_or_404(BloodRequest, pk=pk)
    try:
        donor = request.user.donor_profile
    except Donor.DoesNotExist:
        messages.error(request, 'Only registered donors can accept requests.')
        return redirect('home')

    blood_request.assigned_donor = donor
    blood_request.status = 'accepted'
    blood_request.save()

    # Send in-app notification to hospital
    send_notification(
        blood_request.requester,
        'Blood Request Accepted',
        f'Donor {request.user.get_full_name()} has accepted your request for {blood_request.patient_name}. Contact: {donor.phone}',
        'success'
    )

    # Send SMS to hospital contact
    try:
        sms_message = (
            f"[BLOODLINK KANKIA]\n"
            f"Good news! A donor accepted your blood request.\n"
            f"Patient: {blood_request.patient_name}\n"
            f"Blood Group: {blood_request.blood_group}\n"
            f"Donor: {request.user.get_full_name()}\n"
            f"Donor Phone: {donor.phone}\n"
            f"Please contact them immediately."
        )
        send_sms(blood_request.contact_phone, sms_message)
    except Exception as e:
        print(f"SMS notification error: {e}")

    messages.success(request, 'You have accepted this blood request!')
    return redirect('donor_dashboard')


@login_required
def fulfill_request(request, pk):
    blood_request = get_object_or_404(BloodRequest, pk=pk, requester=request.user)
    blood_request.status = 'fulfilled'
    blood_request.fulfilled_at = timezone.now()
    blood_request.save()

    if blood_request.assigned_donor:
        donor = blood_request.assigned_donor
        DonationHistory.objects.create(
            donor=donor,
            blood_request=blood_request,
            units_donated=blood_request.units_needed,
            donation_date=timezone.now().date(),
            hospital=blood_request.hospital_name,
        )
        donor.total_donations += 1
        donor.last_donation_date = timezone.now().date()
        donor.save()

        send_notification(
            donor.user,
            'Thank You!',
            f'Thank you for donating blood to {blood_request.patient_name}. Your generosity saves lives!',
            'success'
        )

    messages.success(request, 'Request marked as fulfilled. Donation recorded.')
    return redirect('hospital_dashboard')


# ─────────────────────── Search ───────────────────────

def search_donors(request):
    form = DonorSearchForm(request.GET or None)
    donors = Donor.objects.all()

    if form.is_valid():
        bg = form.cleaned_data.get('blood_group')
        ward = form.cleaned_data.get('ward')
        available = form.cleaned_data.get('available_only')

        if bg:
            compatible = get_compatible_blood_groups(bg)
            donors = donors.filter(blood_group__in=compatible)
        if ward:
            donors = donors.filter(ward=ward)
        if available:
            donors = donors.filter(is_available=True)

    return render(request, 'core/search.html', {'form': form, 'donors': donors})


# ─────────────────────── Notifications ───────────────────────

@login_required
def notifications(request):
    notifs = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')
    
    # Mark all as read
    notifs.filter(is_read=False).update(is_read=True)
    
    # Get pending requests for donor to accept
    pending_requests = []
    try:
        donor = request.user.donor_profile
        from .models import BLOOD_GROUP_CHOICES
        compatible = get_compatible_blood_groups(donor.blood_group)
        pending_requests = BloodRequest.objects.filter(
            blood_group__in=compatible,
            status='pending'
        ).order_by('-created_at')
    except:
        pass
    
    return render(request, 'core/notifications.html', {
        'notifications': notifs,
        'pending_requests': pending_requests,
    })


# ─────────────────────── Admin Views ───────────────────────

@login_required
def admin_dashboard(request):
    if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'admin')):
        messages.error(request, 'Access denied.')
        return redirect('home')

    blood_group_stats = []
    for bg, label in BLOOD_GROUP_CHOICES:
        count = Donor.objects.filter(blood_group=bg, is_available=True).count()
        blood_group_stats.append({'group': bg, 'count': count})

    context = {
        'total_donors': Donor.objects.count(),
        'available_donors': Donor.objects.filter(is_available=True).count(),
        'total_requests': BloodRequest.objects.count(),
        'pending_requests': BloodRequest.objects.filter(status='pending').count(),
        'fulfilled_requests': BloodRequest.objects.filter(status='fulfilled').count(),
        'total_hospitals': Hospital.objects.count(),
        'total_users': User.objects.count(),
        'recent_requests': BloodRequest.objects.order_by('-created_at')[:10],
        'recent_donors': Donor.objects.order_by('-created_at')[:10],
        'blood_group_stats': blood_group_stats,
        'emergency_requests': BloodRequest.objects.filter(status='pending', urgency='emergency').count(),
    }
    return render(request, 'admin_panel/dashboard.html', context)


@login_required
def admin_donors(request):
    if not request.user.is_superuser:
        return redirect('home')
    donors = Donor.objects.select_related('user').all()
    return render(request, 'admin_panel/donors.html', {'donors': donors})


@login_required
def admin_requests(request):
    if not request.user.is_superuser:
        return redirect('home')
    requests_qs = BloodRequest.objects.select_related('requester', 'assigned_donor__user').all()
    return render(request, 'admin_panel/requests.html', {'requests': requests_qs})


@login_required
def admin_hospitals(request):
    if not request.user.is_superuser:
        return redirect('home')
    hospitals = Hospital.objects.select_related('user').all()
    return render(request, 'admin_panel/hospitals.html', {'hospitals': hospitals})


@login_required
def verify_hospital(request, pk):
    if not request.user.is_superuser:
        return redirect('home')
    hospital = get_object_or_404(Hospital, pk=pk)
    hospital.is_verified = not hospital.is_verified
    hospital.save()
    status = 'verified' if hospital.is_verified else 'unverified'
    messages.success(request, f'{hospital.hospital_name} has been {status}.')
    return redirect('admin_hospitals')


@login_required
def toggle_donor_availability(request, pk):
    if not request.user.is_superuser:
        return redirect('home')
    donor = get_object_or_404(Donor, pk=pk)
    donor.is_available = not donor.is_available
    donor.save()
    messages.success(request, f'Donor availability updated.')
    return redirect('admin_donors')


# ─────────────────────── PDF Reports ───────────────────────

@login_required
def export_donors_pdf(request):
    if not request.user.is_superuser:
        return redirect('home')

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1.5*cm, leftMargin=1.5*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    title_style, subtitle_style, heading_style, normal_style = get_pdf_styles()
    elements = []

    donors = Donor.objects.select_related('user').all()
    available = donors.filter(is_available=True).count()

    build_pdf_header(
        elements,
        'DONORS REPORT',
        f'Total Donors: {donors.count()} | Available: {available} | Unavailable: {donors.count() - available}'
    )

    summary_data = [
        ['Total Donors', 'Available', 'Unavailable', 'Total Donations Given'],
        [
            str(donors.count()),
            str(available),
            str(donors.count() - available),
            str(sum(d.total_donations for d in donors))
        ]
    ]
    summary_table = Table(summary_data, colWidths=[4*cm, 4*cm, 4*cm, 5*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c0392b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 1), (-1, 1), 13),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0, 1), (-1, 1), colors.HexColor('#c0392b')),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#fff5f5')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.6*cm))

    elements.append(Paragraph('All Registered Donors', heading_style))
    table_data = [['#', 'Full Name', 'Blood Group', 'Ward', 'Phone', 'Donations', 'Status']]

    for i, donor in enumerate(donors, 1):
        table_data.append([
            str(i),
            donor.user.get_full_name() or donor.user.username,
            donor.blood_group,
            donor.ward,
            donor.phone,
            str(donor.total_donations),
            'Available' if donor.is_available else 'Unavailable',
        ])

    col_widths = [1*cm, 4*cm, 2.5*cm, 3.5*cm, 3*cm, 2.5*cm, 2.5*cm]
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#922b21')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdf2f2')]),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dddddd')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))

    for i, donor in enumerate(donors, 1):
        color = colors.HexColor('#27ae60') if donor.is_available else colors.HexColor('#c0392b')
        table.setStyle(TableStyle([
            ('TEXTCOLOR', (6, i), (6, i), color),
            ('FONTNAME', (6, i), (6, i), 'Helvetica-Bold'),
        ]))

    elements.append(table)
    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#dddddd')))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(
        'BloodLink Kankia — Confidential Report | Kankia LGA Blood Donation Management System',
        subtitle_style
    ))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="BloodLink_Donors_Report.pdf"'
    return response


@login_required
def export_requests_pdf(request):
    if not request.user.is_superuser:
        return redirect('home')

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1.5*cm, leftMargin=1.5*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    title_style, subtitle_style, heading_style, normal_style = get_pdf_styles()
    elements = []

    requests_qs = BloodRequest.objects.all()
    pending = requests_qs.filter(status='pending').count()
    fulfilled = requests_qs.filter(status='fulfilled').count()
    emergency = requests_qs.filter(urgency='emergency').count()

    build_pdf_header(
        elements,
        'BLOOD REQUESTS REPORT',
        f'Total: {requests_qs.count()} | Fulfilled: {fulfilled} | Pending: {pending} | Emergency: {emergency}'
    )

    summary_data = [
        ['Total Requests', 'Pending', 'Accepted', 'Fulfilled', 'Emergency'],
        [
            str(requests_qs.count()),
            str(pending),
            str(requests_qs.filter(status='accepted').count()),
            str(fulfilled),
            str(emergency),
        ]
    ]
    summary_table = Table(summary_data, colWidths=[3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm, 3.5*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c0392b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 1), (-1, 1), 13),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0, 1), (-1, 1), colors.HexColor('#c0392b')),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#fff5f5')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.6*cm))

    elements.append(Paragraph('All Blood Requests', heading_style))
    table_data = [['#', 'Patient', 'Blood', 'Units', 'Urgency', 'Ward', 'Hospital', 'Status', 'Date']]

    for i, req in enumerate(requests_qs, 1):
        table_data.append([
            str(i),
            req.patient_name,
            req.blood_group,
            str(req.units_needed),
            req.urgency.upper(),
            req.ward,
            req.hospital_name[:20],
            req.status.upper(),
            req.created_at.strftime('%d/%m/%Y'),
        ])

    col_widths = [0.8*cm, 3*cm, 1.5*cm, 1.2*cm, 2*cm, 2.8*cm, 3*cm, 2*cm, 2.2*cm]
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#922b21')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ('ALIGN', (5, 1), (6, -1), 'LEFT'),
        ('FONTSIZE', (0, 1), (-1, -1), 7.5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdf2f2')]),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dddddd')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#dddddd')))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(
        'BloodLink Kankia — Confidential Report | Kankia LGA Blood Donation Management System',
        subtitle_style
    ))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="BloodLink_Requests_Report.pdf"'
    return response


@login_required
def export_summary_pdf(request):
    if not request.user.is_superuser:
        return redirect('home')

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    title_style, subtitle_style, heading_style, normal_style = get_pdf_styles()
    elements = []

    build_pdf_header(elements, 'SYSTEM SUMMARY REPORT', 'Overall Statistics Overview')

    donors = Donor.objects.all()
    requests_qs = BloodRequest.objects.all()
    hospitals = Hospital.objects.all()

    elements.append(Paragraph('System Statistics', heading_style))
    summary_data = [
        ['CATEGORY', 'DESCRIPTION', 'COUNT'],
        ['Donors', 'Total Registered Donors', str(donors.count())],
        ['Available', 'Donors Available to Donate', str(donors.filter(is_available=True).count())],
        ['Unavailable', 'Donors Currently Unavailable', str(donors.filter(is_available=False).count())],
        ['Requests', 'Total Blood Requests', str(requests_qs.count())],
        ['Pending', 'Requests Awaiting Response', str(requests_qs.filter(status='pending').count())],
        ['Accepted', 'Requests Accepted by Donors', str(requests_qs.filter(status='accepted').count())],
        ['Fulfilled', 'Successfully Fulfilled Requests', str(requests_qs.filter(status='fulfilled').count())],
        ['Emergency', 'Emergency Level Requests', str(requests_qs.filter(urgency='emergency').count())],
        ['Hospitals', 'Registered Hospitals', str(hospitals.count())],
        ['Verified', 'Verified Hospitals', str(hospitals.filter(is_verified=True).count())],
        ['Users', 'Total System Users', str(User.objects.count())],
    ]

    summary_table = Table(summary_data, colWidths=[5*cm, 8*cm, 4*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c0392b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('FONTNAME', (2, 1), (2, -1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (2, 1), (2, -1), colors.HexColor('#c0392b')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdf2f2')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.8*cm))

    elements.append(Paragraph('Donors by Blood Group', heading_style))
    bg_data = [['Blood Group', 'Total Donors', 'Available', 'Unavailable']]
    for bg, label in BLOOD_GROUP_CHOICES:
        total = donors.filter(blood_group=bg).count()
        avail = donors.filter(blood_group=bg, is_available=True).count()
        bg_data.append([label, str(total), str(avail), str(total - avail)])

    bg_table = Table(bg_data, colWidths=[4*cm, 4*cm, 4*cm, 4*cm])
    bg_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#922b21')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdf2f2')]),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dddddd')),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    elements.append(bg_table)
    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#dddddd')))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(
        'BloodLink Kankia — Confidential Report | Kankia LGA Blood Donation Management System',
        subtitle_style
    ))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="BloodLink_Summary_Report.pdf"'
    return response