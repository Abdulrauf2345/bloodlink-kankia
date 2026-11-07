# 🩸 BloodLink Kankia
## Smart Blood Donation Management System
### A Case Study of General Hospital Kankia, Kankia Local Government Area, Katsina State, Nigeria

---

> **"Connecting donors, hospitals, and patients digitally — saving lives one notification at a time."**

---

## 📌 About The Project

**BloodLink Kankia** is a fully featured web-based Smart Blood Donation Management System developed as an academic case study for General Hospital Kankia, Kankia Local Government Area, Katsina State, Nigeria.

The system addresses the critical challenge of blood scarcity in rural and semi-urban communities by digitally connecting blood donors, hospitals, and patients in real time. It replaces manual, paper-based processes with an intelligent, role-based web platform that features smart donor matching, emergency SMS alerts, in-app notifications, and professional PDF reporting.

---

## 🎯 Objectives

- Provide a digital registry of willing blood donors across Kankia LGA
- Enable hospitals and patients to submit blood requests electronically
- Automatically match blood requests to compatible donors using medical compatibility rules
- Send real-time SMS alerts to matching donors for urgent and emergency cases
- Equip administrators with analytics dashboards and downloadable PDF reports
- Improve blood availability response time across all wards in Kankia LGA

---

## ✨ Key Features

### 🔐 Authentication System
- Secure user registration with role selection
- Login and logout with session management
- Django built-in password hashing and security
- Role-based access control — Admin, Donor, Hospital

### 👥 User Roles
| Role | Description |
|------|-------------|
| **Admin** | Full system control — manage donors, hospitals, requests, generate reports |
| **Donor** | Register, manage profile, view notifications, accept blood requests |
| **Hospital** | Submit blood requests, search donors, track request status |

### 🩸 Smart Donor Matching
- Automatic blood group compatibility matching using real medical rules
- Location-aware filtering — nearby ward donors are prioritised first
- Availability status monitoring — only available donors are surfaced
- 8-week donation cooldown enforcement per donor

### 🚨 Blood Request System
- Create blood requests with Normal, Urgent, or Emergency priority levels
- Real-time request status tracking — Pending, Accepted, Fulfilled
- Donors can accept requests directly from the platform
- Hospitals can mark requests as fulfilled after donation

### 📱 SMS Alert System (Termii API)
- Automatic SMS sent to matching donors for Urgent and Emergency requests
- SMS sent to hospital contact when a donor accepts their request
- Nigerian phone number formatting — supports all networks (MTN, Airtel, Glo, 9mobile)
- Test mode for development — prints SMS content to terminal without spending credits
- Live mode for production — switches with a single settings change

### 🔔 In-App Notification System
- Real-time in-app notifications for all blood request events
- Notification types — Info, Urgent, Success, Warning
- Unread notification badge in navigation bar
- Full notification history with read/unread status tracking

### 📊 Admin Dashboard and Analytics
- Live system statistics — total donors, requests, hospitals, emergency cases
- Interactive bar chart showing donor distribution by blood group (Chart.js)
- Recent blood requests and recent donors tables
- Manage and toggle donor availability
- Verify and manage registered hospitals

### 📄 PDF Report Generation (ReportLab)
- **Donors PDF Report** — complete donor list with blood group, ward, phone, status, total donations
- **Blood Requests PDF Report** — all requests with urgency, status, patient details, dates
- **System Summary PDF Report** — full system statistics with blood group breakdown table
- All reports branded with BloodLink Kankia header, generated timestamp, and footer
- Professional formatting with alternating row colours and styled summary cards

### 🔍 Search and Filter System
- Search donors by blood group using medical compatibility rules
- Filter donors by ward across all Kankia LGA wards
- Available donors only filter
- Public access — anyone can search without registering

### 📋 Donation History
- Individual donor donation records with date, hospital, and units donated
- Automatic donation history creation when a request is fulfilled
- Manual donation record entry for offline donations
- Total donation count tracked per donor

### 🛡️ Security
- CSRF protection on every form
- Login required decorators on all protected views
- Role-based route protection — admin routes locked to superusers
- Form validation and sanitization throughout
- Secure password hashing using Django's PBKDF2 algorithm

---

## 🏗️ System Architecture

The system follows Django's **Model-View-Template (MVT)** architectural pattern:

```
Presentation Layer   →  Bootstrap 5 HTML Templates
Business Logic Layer →  Django Views (Python)
Data Access Layer    →  Django ORM
Database Layer       →  SQLite (Development) / PostgreSQL (Production)
```

---

## 📁 Project Structure

```
bloodbank/
├── bloodbank/                  ← Django project configuration
│   ├── settings.py             ← All settings including Termii SMS config
│   ├── urls.py                 ← Root URL configuration
│   └── wsgi.py                 ← WSGI deployment entry point
│
├── core/                       ← Main application module
│   ├── models.py               ← 6 database models
│   ├── views.py                ← All views, PDF generation, SMS logic
│   ├── urls.py                 ← 30+ URL routes
│   ├── forms.py                ← All Django forms with Bootstrap styling
│   ├── admin.py                ← Django admin panel configuration
│   └── apps.py                 ← App configuration
│
├── templates/                  ← All HTML templates
│   ├── base.html               ← Base template with navbar, sidebar, footer
│   ├── core/
│   │   ├── home.html           ← Public home page with live stats
│   │   ├── about.html          ← About page
│   │   ├── search.html         ← Donor search and filter page
│   │   └── notifications.html  ← Notification centre
│   ├── donor/
│   │   ├── dashboard.html      ← Donor dashboard
│   │   ├── profile_setup.html  ← Donor profile setup
│   │   ├── edit_profile.html   ← Edit donor profile
│   │   ├── history.html        ← Donation history
│   │   └── add_donation.html   ← Add donation record
│   ├── hospital/
│   │   ├── dashboard.html      ← Hospital dashboard
│   │   ├── profile_setup.html  ← Hospital profile setup
│   │   ├── create_request.html ← Create blood request
│   │   └── request_detail.html ← Request detail with compatible donors
│   ├── admin_panel/
│   │   ├── dashboard.html      ← Admin dashboard with charts
│   │   ├── donors.html         ← Manage all donors
│   │   ├── requests.html       ← Manage all blood requests
│   │   └── hospitals.html      ← Manage all hospitals
│   └── registration/
│       ├── login.html          ← Login page
│       └── register.html       ← Registration page
│
├── static/                     ← Static assets (CSS, JS, images)
├── manage.py                   ← Django management utility
├── requirements.txt            ← Python dependencies
└── README.md                   ← This file
```

---

## 🗄️ Database Models

| Model | Description |
|-------|-------------|
| **UserProfile** | Extends Django User with role (admin/donor/hospital), phone, ward |
| **Donor** | Blood group, availability, ward, donation history, medical info |
| **Hospital** | Hospital name, registration number, ward, verification status |
| **BloodRequest** | Patient, blood group, urgency, ward, status, assigned donor |
| **DonationHistory** | Donor, date, hospital, units donated, linked request |
| **Notification** | Recipient, title, message, type, read status |

---

## 🩸 Blood Group Compatibility Rules

The system implements real medical blood group compatibility:

| Recipient | Compatible Donors |
|-----------|------------------|
| **O-** | O- only |
| **O+** | O-, O+ |
| **A-** | O-, A- |
| **A+** | O-, O+, A-, A+ |
| **B-** | O-, B- |
| **B+** | O-, O+, B-, B+ |
| **AB-** | O-, A-, B-, AB- |
| **AB+** | All blood groups (Universal Recipient) |

> **O- is the Universal Donor** — compatible with all recipient blood groups.

---

## 🔗 Key URLs

| Page | URL | Access |
|------|-----|--------|
| Home | `/` | Public |
| About | `/about/` | Public |
| Search Donors | `/search/` | Public |
| Register | `/register/` | Public |
| Login | `/login/` | Public |
| Dashboard Router | `/dashboard/` | Authenticated |
| Donor Dashboard | `/donor/dashboard/` | Donor |
| Edit Donor Profile | `/donor/profile/edit/` | Donor |
| Donation History | `/donor/history/` | Donor |
| Hospital Dashboard | `/hospital/dashboard/` | Hospital |
| Create Blood Request | `/hospital/request/new/` | Hospital |
| Notifications | `/notifications/` | Authenticated |
| Admin Dashboard | `/admin-panel/` | Admin |
| Manage Donors | `/admin-panel/donors/` | Admin |
| Manage Requests | `/admin-panel/requests/` | Admin |
| Manage Hospitals | `/admin-panel/hospitals/` | Admin |
| Donors PDF Report | `/admin-panel/export/donors/` | Admin |
| Requests PDF Report | `/admin-panel/export/requests/` | Admin |
| Summary PDF Report | `/admin-panel/export/summary/` | Admin |
| Django Admin | `/admin/` | Superuser |

---

## 🛠️ Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Language** | Python | 3.10+ |
| **Framework** | Django | 4.2+ |
| **Frontend** | Bootstrap | 5.3 |
| **Icons** | Font Awesome | 6.4 |
| **Charts** | Chart.js | Latest |
| **PDF Generation** | ReportLab | 4.5 |
| **SMS Gateway** | Termii API | v3 |
| **Database** | SQLite (Dev) / PostgreSQL (Prod) | — |
| **Font** | Google Fonts — Inter | — |

---

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or higher
- pip package manager

---

### Step 1 — Extract and Open Project
Extract the downloaded ZIP file and open the `bloodbank` folder in VS Code.

---

### Step 2 — Create Virtual Environment
```bash
cd bloodbank

# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Mac/Linux
source venv/bin/activate
```

You will see `(venv)` appear in your terminal when activated successfully.

---

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

This installs Django, ReportLab, Pillow, and Requests automatically.

---

### Step 4 — Create Static Folders
```bash
mkdir static
mkdir static\css
mkdir static\js
mkdir static\images
```

---

### Step 5 — Run Migrations
```bash
python manage.py makemigrations core
python manage.py migrate
```

---

### Step 6 — Create Admin Account
```bash
python manage.py createsuperuser
```

Enter your username, email, and password when prompted. Nothing will appear when typing the password — this is normal.

---

### Step 7 — Start the Server
```bash
python manage.py runserver
```

Open your browser at:
```
http://127.0.0.1:8000
```

Admin panel at:
```
http://127.0.0.1:8000/admin-panel/
```

Django admin at:
```
http://127.0.0.1:8000/admin/
```

---

## 📱 SMS Configuration (Termii)

The system is pre-configured in **test mode** — SMS messages are printed to the terminal instead of being sent to real phones. This allows full testing without spending credits.

### Enable Real SMS
1. Create a free account at [termii.com](https://termii.com)
2. Copy your API Key from the dashboard
3. Update `bloodbank/settings.py`:

```python
TERMII_API_KEY = 'your-api-key-here'
TERMII_SENDER_ID = 'BloodLink'
TERMII_BASE_URL = 'https://v3.api.termii.com/api/sms/send'
TERMII_TEST_MODE = False
```

4. Fund your Termii wallet (minimum ₦500 recommended)

### SMS Triggers

| Event | SMS Sent To |
|-------|------------|
| Urgent blood request created | All matching compatible donors |
| Emergency blood request created | All matching compatible donors |
| Donor accepts a blood request | Hospital contact phone number |

---

## 📄 PDF Reports

Three professional downloadable PDF reports are available from the Admin Dashboard sidebar:

| Report | URL | Contents |
|--------|-----|----------|
| Donors PDF | `/admin-panel/export/donors/` | All donors with blood group, ward, phone, donations, status |
| Requests PDF | `/admin-panel/export/requests/` | All blood requests with urgency, status, patient, date |
| Summary PDF | `/admin-panel/export/summary/` | Full system statistics and blood group breakdown |

All reports include BloodLink Kankia branding, generation timestamp, and confidentiality footer.

---

## 🚀 Deployment

### Option 1 — PythonAnywhere (Free, Recommended)
1. Sign up at [pythonanywhere.com](https://pythonanywhere.com)
2. Upload project files via the Files tab
3. Create a Web App → Manual config → Python 3.10
4. Set the virtualenv path and WSGI file
5. Set `DEBUG = False` and add domain to `ALLOWED_HOSTS`
6. Run `python manage.py collectstatic`

### Option 2 — Railway.app
1. Push project to GitHub
2. Connect repository at [railway.app](https://railway.app)
3. Add environment variables — `SECRET_KEY`, `DEBUG=False`
4. Railway auto-detects Django and deploys automatically

### Option 3 — VPS (DigitalOcean / AWS)
1. Install Nginx and Gunicorn
2. Run: `gunicorn bloodbank.wsgi:application`
3. Configure Nginx as reverse proxy
4. Switch to PostgreSQL for production database

### Production Checklist
- [ ] `DEBUG = False` in settings.py
- [ ] Strong `SECRET_KEY` stored as environment variable
- [ ] `ALLOWED_HOSTS` set to your domain name
- [ ] Switch to PostgreSQL database
- [ ] Run `python manage.py collectstatic`
- [ ] Set `TERMII_TEST_MODE = False`
- [ ] Fund Termii wallet for SMS credits

---

## 🗃️ Database Notes

The system uses **SQLite** during development — zero configuration required.

For production, switch to **PostgreSQL** in `settings.py`:

```python
# Development (Active)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Production (PostgreSQL — Ready for Deployment)
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': 'bloodlink_db',
#         'USER': 'bloodlink_user',
#         'PASSWORD': 'your_password',
#         'HOST': 'localhost',
#         'PORT': '5432',
#     }
# }
```

Django's ORM abstraction ensures **zero application code changes** are required when switching databases.

---

## 🧪 Testing Results

The system passed all functional tests across every module:

| Module | Tests | Status |
|--------|-------|--------|
| Authentication | Register, Login, Logout, Role Redirect | ✅ Passed |
| Donor Module | Dashboard, Profile, Edit, History, Notifications | ✅ Passed |
| Hospital Module | Dashboard, Create Request, View Detail, Fulfill | ✅ Passed |
| Admin Module | Dashboard, Donors, Requests, Hospitals, Verify | ✅ Passed |
| SMS System | Emergency Alert, Acceptance Alert, Test Mode | ✅ Passed |
| PDF Reports | Donors PDF, Requests PDF, Summary PDF | ✅ Passed |
| Search System | By Blood Group, By Ward, Available Only | ✅ Passed |
| Notifications | Create, Display, Mark as Read | ✅ Passed |

---

## 👨‍💻 System Information

| Item | Details |
|------|---------|
| **System Name** | BloodLink Kankia |
| **Version** | 1.0 |
| **Case Study** | General Hospital Kankia, Kankia LGA, Katsina State |
| **Framework** | Python Django 4.2 |
| **Database** | SQLite (Development) |
| **SMS Provider** | Termii Nigeria |
| **PDF Library** | ReportLab 4.5 |
| **Time Zone** | Africa/Lagos |
| **Year** | 2026 |

---

*Smart Blood Donation Management System — BloodLink Kankia v1.0*
*Developed as a case study for Kankia Local Government Area, Katsina State, Nigeria*
*© 2026 BloodLink Kankia. Saving lives through digital connection.*
