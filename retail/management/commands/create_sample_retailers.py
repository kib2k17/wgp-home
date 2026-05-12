"""
Management command to create sample retailers for testing.
Usage:
    python manage.py create_sample_retailers
    python manage.py create_sample_retailers --created-by rmo_user
"""
from django.core.management.base import BaseCommand
from accounts.models import User
from retail.models import Retailer


SAMPLE_DATA = [
    {
        "retailer_name": "Caraga Fresh Market",
        "owner_name": "Juan Dela Cruz",
        "phone_number": "09171234567",
        "email": "caragafresh@example.com",
        "house_number": "123",
        "street": "Rizal Street",
        "barangay": "Barangay 1",
        "city_municipality": "Butuan City",
        "province": "Agusan del Norte",
        "region": "Caraga",
        "business_permit_number": "BP-2024-001",
        "tin_number": "123-456-789-000",
        "is_active": True,
    },
    {
        "retailer_name": "Butuan Grocery Store",
        "owner_name": "Maria Santos",
        "phone_number": "09172345678",
        "email": "butuangrocery@example.com",
        "house_number": "456",
        "street": "Aguinaldo Avenue",
        "barangay": "Barangay 2",
        "city_municipality": "Butuan City",
        "province": "Agusan del Norte",
        "region": "Caraga",
        "business_permit_number": "BP-2024-002",
        "tin_number": "234-567-890-000",
        "is_active": True,
    },
    {
        "retailer_name": "Cabadbaran Community Store",
        "owner_name": "Pedro Garcia",
        "phone_number": "09173456789",
        "email": "cabadbaranstore@example.com",
        "house_number": "789",
        "street": "Luna Street",
        "barangay": "Barangay 3",
        "city_municipality": "Cabadbaran",
        "province": "Agusan del Norte",
        "region": "Caraga",
        "business_permit_number": "BP-2024-003",
        "tin_number": "345-678-901-000",
        "is_active": True,
    },
    {
        "retailer_name": "Bayugan Public Market Stall",
        "owner_name": "Ana Flores",
        "phone_number": "09174567890",
        "email": "bayuganmarket@example.com",
        "house_number": "321",
        "street": "Bonifacio Street",
        "barangay": "Barangay 4",
        "city_municipality": "Bayugan",
        "province": "Agusan del Sur",
        "region": "Caraga",
        "business_permit_number": "BP-2024-004",
        "tin_number": "456-789-012-000",
        "is_active": True,
    },
    {
        "retailer_name": "Prosperidad Mini Mart",
        "owner_name": "Roberto Ramos",
        "phone_number": "09175678901",
        "email": "prosperidadmart@example.com",
        "house_number": "654",
        "street": "Mabini Street",
        "barangay": "Barangay 5",
        "city_municipality": "Prosperidad",
        "province": "Agusan del Sur",
        "region": "Caraga",
        "business_permit_number": "BP-2024-005",
        "tin_number": "567-890-123-000",
        "is_active": True,
    },
    {
        "retailer_name": "Tandag Central Store",
        "owner_name": "Liza Reyes",
        "phone_number": "09176789012",
        "email": "tandagcentral@example.com",
        "house_number": "987",
        "street": "Quezon Avenue",
        "barangay": "Barangay 6",
        "city_municipality": "Tandag",
        "province": "Surigao del Sur",
        "region": "Caraga",
        "business_permit_number": "BP-2024-006",
        "tin_number": "678-901-234-000",
        "is_active": True,
    },
    {
        "retailer_name": "Surigao City Supermarket",
        "owner_name": "Carla Castro",
        "phone_number": "09177890123",
        "email": "surigaosuper@example.com",
        "house_number": "147",
        "street": "Borromeo Street",
        "barangay": "Barangay 7",
        "city_municipality": "Surigao City",
        "province": "Surigao del Norte",
        "region": "Caraga",
        "business_permit_number": "BP-2024-007",
        "tin_number": "789-012-345-000",
        "is_active": True,
    },
    {
        "retailer_name": "Bislig Corner Store",
        "owner_name": "Miguel Domingo",
        "phone_number": "09178901234",
        "email": "bisligcorner@example.com",
        "house_number": "258",
        "street": "Osmeña Street",
        "barangay": "Barangay 8",
        "city_municipality": "Bislig",
        "province": "Surigao del Sur",
        "region": "Caraga",
        "business_permit_number": "BP-2024-008",
        "tin_number": "890-123-456-000",
        "is_active": True,
    },
    {
        "retailer_name": "Butuan Express Mart",
        "owner_name": "Jose Martinez",
        "phone_number": "09179012345",
        "email": "butuanexpress@example.com",
        "house_number": "369",
        "street": "Burgos Street",
        "barangay": "Barangay 9",
        "city_municipality": "Butuan City",
        "province": "Agusan del Norte",
        "region": "Caraga",
        "business_permit_number": "BP-2024-009",
        "tin_number": "901-234-567-000",
        "is_active": True,
    },
    {
        "retailer_name": "Cabadbaran Food Hub",
        "owner_name": "Rosa Villanueva",
        "phone_number": "09170123456",
        "email": "cabadbaranfoodhub@example.com",
        "house_number": "741",
        "street": "Gomez Street",
        "barangay": "Barangay 10",
        "city_municipality": "Cabadbaran",
        "province": "Agusan del Norte",
        "region": "Caraga",
        "business_permit_number": "BP-2024-010",
        "tin_number": "012-345-678-000",
        "is_active": False,  # One inactive retailer for testing
    },
]


class Command(BaseCommand):
    help = "Create sample retailers for testing"

    def add_arguments(self, parser):
        parser.add_argument(
            "--created-by",
            type=str,
            help="Username to set as created_by (optional)",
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
        skipped = 0

        for data in SAMPLE_DATA:
            retailer_name = data["retailer_name"]
            barangay = data["barangay"]
            
            # Check if retailer already exists (by name and barangay)
            if Retailer.objects.filter(
                retailer_name=retailer_name, barangay=barangay
            ).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f'Retailer "{retailer_name}" in {barangay} already exists. Skipping.'
                    )
                )
                skipped += 1
                continue

            retailer = Retailer.objects.create(
                retailer_name=data["retailer_name"],
                owner_name=data["owner_name"],
                phone_number=data.get("phone_number"),
                email=data.get("email"),
                house_number=data.get("house_number"),
                street=data.get("street"),
                barangay=data["barangay"],
                city_municipality=data["city_municipality"],
                province=data["province"],
                region=data.get("region", "Caraga"),
                business_permit_number=data.get("business_permit_number"),
                tin_number=data.get("tin_number"),
                is_active=data.get("is_active", True),
                created_by=created_by_user,
            )

            created += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f'Created retailer: "{retailer.retailer_name}" in {retailer.barangay}'
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nSample retailers processed: {created} created, {skipped} skipped."
            )
        )

