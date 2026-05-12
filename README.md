# WGP-HOME - Walang Gutom Program – Holistic Operation and Monitoring Evaluation System

A comprehensive Django-based system designed to consolidate beneficiary data, streamline field operations, and strengthen coordination between functional units for the Walang Gutom Program (WGP) – RPMO Caraga.

## Features

- **Role-Based Access Control**: Six distinct user roles with specific permissions
- **Beneficiary Management**: Complete beneficiary and household member management
- **Compliance Tracking**: Attendance and compliance verification system
- **Retail Management**: Retailer management and redemption tracking
- **Grievance Management**: Complaint, query, and feedback resolution system
- **Social Welfare**: Household visits, case management, and exemption requests
- **Community Engagement**: Compliance tagging and beneficiary status updates
- **Professional UI**: Modern, responsive design using Tailwind CSS

## User Roles

### Super User/Administrator
- Full system access
- User account management
- Approval and correction of tagged records
- Consolidated reporting and data export
- Audit trail monitoring

### Compliance Verification Officer (CVO)
- Encode attendance data
- Tag absents and reasons
- Generate compliance reports
- Update beneficiary status

### Retail Management Officer (RMO)
- Generate attendance lists
- Update redemption status
- Generate settlement reports
- Manage retailer information

### Complaint Resolution Officer (CRO)
- Record grievances (complaints, queries, feedback)
- Update status and action taken
- Manage referrals
- Generate grievance reports

### Social Welfare Officer (SWO)
- Document household visits
- Manage case notes and referrals
- Freeze/unfreeze accounts
- Validate exemption requests

### Community Engagement Coordinator (CEC)
- Tag beneficiary compliance
- Update beneficiary qualifications (DOLE/TESDA)
- Add household members for skills profiling

## Installation

### Prerequisites
- Python 3.12+
- Virtual environment (recommended)

### Setup Instructions

1. **Clone or navigate to the project directory**
   ```bash
   cd WGP-HOME
   ```

2. **Activate virtual environment**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```
   When prompted, select role: `SUPER_USER`

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main application: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Project Structure

```
WGP-HOME/
├── accounts/              # User authentication and management
├── beneficiaries/         # Beneficiary and household member management
├── compliance/           # Compliance verification and attendance
├── retail/              # Retail management and redemptions
├── grievances/          # Grievance management system
├── social_welfare/      # Social welfare and case management
├── community_engagement/ # Community engagement tracking
├── templates/           # HTML templates with Tailwind CSS
├── static/              # Static files (CSS, JS, images)
├── wgp_home/           # Main project configuration
└── manage.py           # Django management script
```

## Security & Compliance

This system is designed with RA 10173 (Data Privacy Act of 2012) compliance in mind:
- Role-based access control ensures data privacy
- Audit trails track user activities
- Secure authentication system
- Data access restrictions based on user roles

## Development

### Running Tests
```bash
python manage.py test
```

### Creating New Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Collecting Static Files
```bash
python manage.py collectstatic
```

## Technology Stack

- **Backend**: Django 6.0.1
- **Frontend**: Tailwind CSS (via CDN)
- **Database**: SQLite (default, can be changed to PostgreSQL/MySQL)
- **Icons**: Font Awesome 6.5.1

## License

© 2025 WGP-RPMO Caraga. All rights reserved.

## Support

For support and inquiries, please contact the WGP-RPMO Caraga administration.

