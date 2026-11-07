from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
]

ROLE_CHOICES = [
    ('admin', 'Admin'),
    ('donor', 'Donor'),
    ('hospital', 'Hospital/Patient'),
]

LGA_WARDS = [
    ('Kankia Central', 'Kankia Central'),
    ('Galadima A', 'Galadima A'),
    ('Galadima B', 'Galadima B'),
    ('Kafinsoli', 'Kafinsoli'),
    ('Tafashiya/Nasarawa', 'Tafashiya/Nasarawa'),
    ('Kunduru/Gyaza', 'Kunduru/Gyaza'),
    ('Fakuwa/Kafin Dangi', 'Fakuwa/Kafin Dangi'),
    ('Sukuntuni', 'Sukuntuni'),
    ('Rimaye', 'Rimaye'),
    ('Gachi', 'Gachi'),
    ('Tsa/Magam', 'Tsa/Magam'),
]

STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('accepted', 'Accepted'),
    ('rejected', 'Rejected'),
    ('fulfilled', 'Fulfilled'),
]

URGENCY_CHOICES = [
    ('normal', 'Normal'),
    ('urgent', 'Urgent'),
    ('emergency', 'Emergency'),
]


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='donor')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    ward = models.CharField(max_length=50, choices=LGA_WARDS, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Donor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='donor_profile')
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female')], default='Male')
    phone = models.CharField(max_length=15)
    address = models.TextField()
    ward = models.CharField(max_length=50, choices=LGA_WARDS)
    is_available = models.BooleanField(default=True)
    last_donation_date = models.DateField(null=True, blank=True)
    medical_conditions = models.TextField(blank=True, help_text="Any known medical conditions")
    total_donations = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.blood_group}"

    def can_donate(self):
        if not self.last_donation_date:
            return True
        days_since = (timezone.now().date() - self.last_donation_date).days
        return days_since >= 56  # 8 weeks minimum gap

    class Meta:
        ordering = ['-created_at']


class Hospital(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hospital_profile')
    hospital_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    ward = models.CharField(max_length=50, choices=LGA_WARDS)
    contact_person = models.CharField(max_length=100)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.hospital_name


class BloodRequest(models.Model):
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blood_requests')
    patient_name = models.CharField(max_length=100)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES)
    units_needed = models.IntegerField(default=1)
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='normal')
    ward = models.CharField(max_length=50, choices=LGA_WARDS)
    hospital_name = models.CharField(max_length=200)
    contact_phone = models.CharField(max_length=15)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_donor = models.ForeignKey(Donor, null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_requests')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    fulfilled_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.patient_name} - {self.blood_group} ({self.urgency})"

    class Meta:
        ordering = ['-created_at']


class DonationHistory(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donation_history')
    blood_request = models.ForeignKey(BloodRequest, on_delete=models.SET_NULL, null=True, blank=True)
    units_donated = models.IntegerField(default=1)
    donation_date = models.DateField()
    hospital = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.donor} - {self.donation_date}"

    class Meta:
        ordering = ['-donation_date']

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    notification_type = models.CharField(max_length=30, default='info',
    choices=[('info','Info'), ('urgent','Urgent'),
             ('success','Success'), ('warning','Warning')])
    related_request = models.ForeignKey('BloodRequest',
            on_delete=models.SET_NULL,
            null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"To: {self.recipient.username} | {self.title}"

    class Meta:
        ordering = ['-created_at']
                