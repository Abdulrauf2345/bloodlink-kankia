from django.contrib import admin
from .models import UserProfile, Donor, Hospital, BloodRequest, DonationHistory, Notification


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'ward', 'created_at']
    list_filter = ['role', 'ward']
    search_fields = ['user__username', 'user__email', 'phone']


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ['user', 'blood_group', 'ward', 'is_available', 'total_donations', 'last_donation_date']
    list_filter = ['blood_group', 'ward', 'is_available', 'gender']
    search_fields = ['user__first_name', 'user__last_name', 'phone']
    list_editable = ['is_available']


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ['hospital_name', 'ward', 'contact_person', 'phone', 'is_verified']
    list_filter = ['ward', 'is_verified']
    search_fields = ['hospital_name', 'registration_number']
    list_editable = ['is_verified']


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ['patient_name', 'blood_group', 'urgency', 'ward', 'status', 'created_at']
    list_filter = ['blood_group', 'urgency', 'status', 'ward']
    search_fields = ['patient_name', 'hospital_name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(DonationHistory)
class DonationHistoryAdmin(admin.ModelAdmin):
    list_display = ['donor', 'units_donated', 'donation_date', 'hospital']
    list_filter = ['donation_date']
    search_fields = ['donor__user__first_name', 'hospital']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'title', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']
    search_fields = ['recipient__username', 'title']

admin.site.site_header = "Smart Blood Donation Management System"
admin.site.site_title = "Blood Bank Admin"
admin.site.index_title = "Kankia LGA Blood Bank Administration"
