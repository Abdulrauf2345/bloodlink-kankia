from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('search/', views.search_donors, name='search_donors'),

    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Password Reset URLs
    path('password-reset/', 
    auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset.html'
    ), 
    name='password_reset'),

    path('password-reset/done/', 
    auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'
    ), 
    name='password_reset_done'),

    path('password-reset-confirm/<uidb64>/<token>/', 
    auth_views.PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html'
    ), 
    name='password_reset_confirm'),

    path('password-reset-complete/', 
    auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html'
    ), 
    name='password_reset_complete'),
    
    # Dashboard router
    path('dashboard/', views.dashboard, name='dashboard'),

    # Donor
    path('donor/setup/', views.donor_profile_setup, name='donor_profile_setup'),
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('donor/profile/edit/', views.edit_donor_profile, name='edit_donor_profile'),
    path('donor/history/', views.donor_history, name='donor_history'),
    path('donor/history/add/', views.add_donation_record, name='add_donation_record'),
    path('donor/accept/<int:pk>/', views.accept_request, name='accept_request'),

    # Hospital
    path('hospital/setup/', views.hospital_profile_setup, name='hospital_profile_setup'),
    path('hospital/dashboard/', views.hospital_dashboard, name='hospital_dashboard'),
    path('hospital/request/new/', views.create_blood_request, name='create_blood_request'),
    path('hospital/request/<int:pk>/', views.request_detail, name='request_detail'),
    path('hospital/request/<int:pk>/fulfill/', views.fulfill_request, name='fulfill_request'),

    # Notifications
    path('notifications/', views.notifications, name='notifications'),

    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/donors/', views.admin_donors, name='admin_donors'),
    path('admin-panel/requests/', views.admin_requests, name='admin_requests'),
    path('admin-panel/hospitals/', views.admin_hospitals, name='admin_hospitals'),
    path('admin-panel/hospitals/<int:pk>/verify/', views.verify_hospital, name='verify_hospital'),
    path('admin-panel/donors/<int:pk>/toggle/', views.toggle_donor_availability, name='toggle_donor_availability'),
    path('admin-panel/export/donors/', views.export_donors_pdf, name='export_donors_csv'),
    path('admin-panel/export/requests/', views.export_requests_pdf, name='export_requests_csv'),
    path('admin-panel/export/summary/', views.export_summary_pdf, name='export_summary_pdf'),
]
