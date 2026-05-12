"""
Management command to fix superuser permissions.
Sets is_staff=True and is_superuser=True for all users with SUPER_USER role.
Usage: python manage.py fix_superuser_permissions
"""
from django.core.management.base import BaseCommand
from accounts.models import User, UserRole


class Command(BaseCommand):
    help = 'Fix superuser permissions - Set is_staff and is_superuser for SUPER_USER role'

    def handle(self, *args, **options):
        super_users = User.objects.filter(role=UserRole.SUPER_USER)
        
        updated_count = 0
        for user in super_users:
            if not user.is_staff or not user.is_superuser:
                user.is_staff = True
                user.is_superuser = True
                user.save()
                updated_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Updated user: {user.username} - is_staff={user.is_staff}, is_superuser={user.is_superuser}'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'↻ User already configured: {user.username}'
                    )
                )
        
        if updated_count > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n✓ Successfully updated {updated_count} super user(s)'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    '\n✓ All super users are already properly configured'
                )
            )

