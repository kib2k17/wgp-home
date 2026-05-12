"""
Management command to create sample beneficiaries for testing.
Usage:
    python manage.py create_sample_beneficiaries
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date

from beneficiaries.models import (
    Beneficiary,
    BeneficiaryStatus,
    BeneficiaryCategory,
)
from accounts.models import User, UserRole


SAMPLE_DATA = [
    {
        "beneficiary_id": "WGP-0001",
        "first_name": "Juan",
        "last_name": "Dela Cruz",
        "gender": "MALE",
        "date_of_birth": date(1985, 5, 14),
        "barangay": "Barangay 1",
        "city_municipality": "Butuan City",
        "province": "Agusan del Norte",
        "category": BeneficiaryCategory.PWD,
        "is_pwd": True,
    },
    {
        "beneficiary_id": "WGP-0002",
        "first_name": "Maria",
        "last_name": "Santos",
        "gender": "FEMALE",
        "date_of_birth": date(1958, 8, 2),
        "barangay": "Barangay 2",
        "city_municipality": "Butuan City",
        "province": "Agusan del Norte",
        "category": BeneficiaryCategory.SENIOR_CITIZEN,
        "is_senior_citizen": True,
    },
    {
        "beneficiary_id": "WGP-0003",
        "first_name": "Liza",
        "last_name": "Reyes",
        "gender": "FEMALE",
        "date_of_birth": date(1992, 3, 21),
        "barangay": "Barangay 3",
        "city_municipality": "Cabadbaran",
        "province": "Agusan del Norte",
        "category": BeneficiaryCategory.SOLO_PARENT,
        "is_solo_parent": True,
    },
    {
        "beneficiary_id": "WGP-0004",
        "first_name": "Pedro",
        "last_name": "Garcia",
        "gender": "MALE",
        "date_of_birth": date(1990, 1, 10),
        "barangay": "Barangay 4",
        "city_municipality": "Bayugan",
        "province": "Agusan del Sur",
        "category": BeneficiaryCategory.FOUR_PS,
        "is_4ps": True,
    },
    {
        "beneficiary_id": "WGP-0005",
        "first_name": "Ana",
        "last_name": "Flores",
        "gender": "FEMALE",
        "date_of_birth": date(1980, 11, 5),
        "barangay": "Barangay 5",
        "city_municipality": "Prosperidad",
        "province": "Agusan del Sur",
        "category": BeneficiaryCategory.WELL_OFF,
        "is_well_off": True,
        "status": BeneficiaryStatus.ARCHIVED,
        "is_archived": True,
    },
    {
        "beneficiary_id": "WGP-0006",
        "first_name": "Roberto",
        "last_name": "Ramos",
        "gender": "MALE",
        "date_of_birth": date(1975, 7, 30),
        "barangay": "Barangay 6",
        "city_municipality": "Tandag",
        "province": "Surigao del Sur",
        "category": BeneficiaryCategory.DECEASED,
        "is_deceased": True,
        "status": BeneficiaryStatus.ARCHIVED,
        "is_archived": True,
    },
    {
        "beneficiary_id": "WGP-0007",
        "first_name": "Carla",
        "last_name": "Castro",
        "gender": "FEMALE",
        "date_of_birth": date(1999, 9, 18),
        "barangay": "Barangay 7",
        "city_municipality": "Surigao City",
        "province": "Surigao del Norte",
        "category": BeneficiaryCategory.NONE,
    },
    {
        "beneficiary_id": "WGP-0008",
        "first_name": "Miguel",
        "last_name": "Domingo",
        "gender": "MALE",
        "date_of_birth": date(2001, 12, 25),
        "barangay": "Barangay 8",
        "city_municipality": "Bislig",
        "province": "Surigao del Sur",
        "category": BeneficiaryCategory.PWD,
        "is_pwd": True,
        "dole_qualified": True,
        "tesda_qualified": True,
    },
]


class Command(BaseCommand):
    help = "Create sample beneficiaries for testing"

    def add_arguments(self, parser):
        parser.add_argument(
            "--created-by",
            type=str,
            help="Username to set as created_by/updated_by (optional)",
        )

    def handle(self, *args, **options):
        created_by_user = None
        username = options.get("created_by")
        if username:
            try:
                created_by_user = User.objects.get(username=username)
            except User.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f'User "{username}" not found. Proceeding without created_by.'
                    )
                )

        created = 0
        updated = 0

        for data in SAMPLE_DATA:
            beneficiary_id = data["beneficiary_id"]
            defaults = {
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "middle_name": data.get("middle_name"),
                "date_of_birth": data["date_of_birth"],
                "gender": data["gender"],
                "barangay": data["barangay"],
                "city_municipality": data["city_municipality"],
                "province": data["province"],
                "region": data.get("region", "Caraga"),
                "status": data.get("status", BeneficiaryStatus.ACTIVE),
                "dole_qualified": data.get("dole_qualified", False),
                "tesda_qualified": data.get("tesda_qualified", False),
                "category": data.get("category", BeneficiaryCategory.NONE),
                "is_pwd": data.get("is_pwd", False),
                "is_senior_citizen": data.get("is_senior_citizen", False),
                "is_solo_parent": data.get("is_solo_parent", False),
                "is_4ps": data.get("is_4ps", False),
                "is_well_off": data.get("is_well_off", False),
                "is_deceased": data.get("is_deceased", False),
                "is_archived": data.get("is_archived", False),
            }

            beneficiary, was_created = Beneficiary.objects.update_or_create(
                beneficiary_id=beneficiary_id,
                defaults=defaults,
            )

            if created_by_user:
                beneficiary.created_by = created_by_user
                beneficiary.updated_by = created_by_user
                if beneficiary.is_archived and not beneficiary.archived_by:
                    beneficiary.archived_by = created_by_user
                    beneficiary.archived_at = timezone.now()
                beneficiary.save()

            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Sample beneficiaries processed: {created} created, {updated} updated."
            )
        )

