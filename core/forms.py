from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Donor, Hospital, BloodRequest, UserProfile, DonationHistory, BLOOD_GROUP_CHOICES, LGA_WARDS, URGENCY_CHOICES


class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}))
    role = forms.ChoiceField(choices=[('donor', 'Donor'), ('hospital', 'Hospital/Patient')], widget=forms.Select(attrs={'class': 'form-select'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})


class DonorProfileForm(forms.ModelForm):
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        required=False
    )

    class Meta:
        model = Donor
        fields = ['blood_group', 'date_of_birth', 'gender', 'phone', 'address', 'ward',
                  'is_available', 'last_donation_date', 'medical_conditions']
        widgets = {
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '08012345678',
                'maxlength': '11',
                'minlength': '11',
                'pattern': '[0-9]{11}',
                'inputmode': 'numeric',
                'title': 'Phone number must be exactly 11 digits (numbers only)',
                'oninput': 'this.value = this.value.replace(/[^0-9]/g, "").slice(0, 11)'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ward': forms.Select(attrs={'class': 'form-select'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'last_donation_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'medical_conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'None'}),
        }


class HospitalProfileForm(forms.ModelForm):
    class Meta:
        model = Hospital
        fields = ['hospital_name', 'registration_number', 'phone', 'address', 'ward', 'contact_person']
        widgets = {
            'hospital_name': forms.TextInput(attrs={'class': 'form-control'}),
            'registration_number': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '08012345678',
                'maxlength': '11',
                'minlength': '11',
                'pattern': '[0-9]{11}',
                'inputmode': 'numeric',
                'title': 'Phone number must be exactly 11 digits (numbers only)',
                'oninput': 'this.value = this.value.replace(/[^0-9]/g, "").slice(0, 11)'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ward': forms.Select(attrs={'class': 'form-select'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
        }


class BloodRequestForm(forms.ModelForm):
    class Meta:
        model = BloodRequest
        fields = ['patient_name', 'blood_group', 'units_needed', 'urgency',
                  'ward', 'hospital_name', 'contact_phone', 'reason']
        widgets = {
            'patient_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Patient's full name"}),
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'units_needed': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'urgency': forms.Select(attrs={'class': 'form-select'}),
            'ward': forms.Select(attrs={'class': 'form-select'}),
            'hospital_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Hospital name'}),
            'contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '08012345678',
                'maxlength': '11',
                'minlength': '11',
                'pattern': '[0-9]{11}',
                'inputmode': 'numeric',
                'title': 'Phone number must be exactly 11 digits (numbers only)',
                'oninput': 'this.value = this.value.replace(/[^0-9]/g, "").slice(0, 11)'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Reason for blood request'}),
        }


class DonorSearchForm(forms.Form):
    blood_group = forms.ChoiceField(
        choices=[('', 'All Blood Groups')] + list(BLOOD_GROUP_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    ward = forms.ChoiceField(
        choices=[('', 'All Wards')] + list(LGA_WARDS),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    available_only = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )


class DonationHistoryForm(forms.ModelForm):
    class Meta:
        model = DonationHistory
        fields = ['units_donated', 'donation_date', 'hospital', 'notes']
        widgets = {
            'units_donated': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'donation_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'hospital': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
