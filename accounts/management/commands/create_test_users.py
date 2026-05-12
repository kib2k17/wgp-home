"""
Management command to create test users with different roles.
Usage: python manage.py create_test_users
"""
from django.core.management.base import BaseCommand
from accounts.models import User, UserRole


class Command(BaseCommand):
    help = 'Creates test users with different roles for WGP-HOME system'

    def handle(self, *args, **options):
        # Test users data
        test_users = [
            {
                'username': 'superuser',
                'password': 'admin123',
                'email': 'admin@wgp.gov.ph',
                'role': UserRole.SUPER_USER,
                'employee_id': 'EMP001',
                'first_name': 'Admin',
                'last_name': 'User',
                'phone_number': '+63-900-000-0001'
            },
            {
                'username': 'cvo_user',
                'password': 'cvo123',
                'email': 'cvo@wgp.gov.ph',
                'role': UserRole.CVO,
                'employee_id': 'EMP002',
                'first_name': 'Compliance',
                'last_name': 'Officer',
                'phone_number': '+63-900-000-0002'
            },
            {
                'username': 'rmo_user',
                'password': 'rmo123',
                'email': 'rmo@wgp.gov.ph',
                'role': UserRole.RMO,
                'employee_id': 'EMP003',
                'first_name': 'Retail',
                'last_name': 'Manager',
                'phone_number': '+63-900-000-0003'
            },
            {
                'username': 'cro_user',
                'password': 'cro123',
                'email': 'cro@wgp.gov.ph',
                'role': UserRole.CRO,
                'employee_id': 'EMP004',
                'first_name': 'Complaint',
                'last_name': 'Resolution',
                'phone_number': '+63-900-000-0004'
            },
            {
                'username': 'swo_user',
                'password': 'swo123',
                'email': 'swo@wgp.gov.ph',
                'role': UserRole.SWO,
                'employee_id': 'EMP005',
                'first_name': 'Social',
                'last_name': 'Welfare',
                'phone_number': '+63-900-000-0005'
            },
            {
                'username': 'cec_user',
                'password': 'cec123',
                'email': 'cec@wgp.gov.ph',
                'role': UserRole.CEC,
                'employee_id': 'EMP006',
                'first_name': 'Community',
                'last_name': 'Engagement',
                'phone_number': '+63-900-000-0006'
            },
        ]

        created_count = 0
        updated_count = 0

        for user_data in test_users:
            username = user_data.pop('username')
            password = user_data.pop('password')
            
            user, created = User.objects.get_or_create(
                username=username,
                defaults=user_data
            )
            
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Created user: {username} ({user.get_role_display()})'
                    )
                )
                created_count += 1
            else:
                # Update existing user's password
                user.set_password(password)
                for key, value in user_data.items():
                    setattr(user, key, value)
                user.save()
                self.stdout.write(
                    self.style.WARNING(
                        f'↻ Updated user: {username} ({user.get_role_display()})'
                    )
                )
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✓ Successfully created {created_count} users'
            )
        )
        if updated_count > 0:
            self.stdout.write(
                self.style.WARNING(
                    f'↻ Updated {updated_count} existing users'
                )
            )
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('LOGIN CREDENTIALS:'))
        self.stdout.write('='*60)
        credentials = [
            ('superuser', 'admin123', UserRole.SUPER_USER.label),
            ('cvo_user', 'cvo123', UserRole.CVO.label),
            ('rmo_user', 'rmo123', UserRole.RMO.label),
            ('cro_user', 'cro123', UserRole.CRO.label),
            ('swo_user', 'swo123', UserRole.SWO.label),
            ('cec_user', 'cec123', UserRole.CEC.label),
        ]
        for username, password, role in credentials:
            self.stdout.write(f'Username: {username:<15} Password: {password:<10} Role: {role}')
        self.stdout.write('='*60)

