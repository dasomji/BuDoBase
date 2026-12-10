"""Create standard synthetic login accounts only in an explicitly selected dev DB."""

import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from budo_app.models import Turnus, TurnusMembership


class Command(BaseCommand):
    help = (
        "Seed admin@test.com, user@test.com and leitung@test.com (password: password)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--turnus-id", type=int)

    def handle(self, *args, **options):
        if not settings.DEBUG or os.environ.get("DJANGO_ENVIRONMENT") == "production":
            raise CommandError(
                "Synthetic accounts are restricted to development/test databases."
            )
        if not os.environ.get("DATABASE_URL"):
            raise CommandError(
                "Select an isolated development/test DATABASE_URL explicitly."
            )
        User = get_user_model()
        with transaction.atomic():
            turnus = None
            if options["turnus_id"] is not None:
                try:
                    turnus = Turnus.objects.get(pk=options["turnus_id"])
                except Turnus.DoesNotExist as error:
                    raise CommandError(
                        "The selected development Turnus does not exist."
                    ) from error
            for role in ("admin", "user", "leitung"):
                email = f"{role}@test.com"
                admin = role == "admin"
                user, created = User.objects.get_or_create(
                    username=email,
                    defaults={"email": email, "is_staff": admin, "is_superuser": admin},
                )
                if created:
                    user.set_password("password")
                    user.save()
                elif not (
                    user.email == email
                    and user.is_active
                    and user.is_staff == admin
                    and user.is_superuser == admin
                    and user.check_password("password")
                ):
                    raise CommandError(
                        "An existing account conflicts with the synthetic seed; nothing changed."
                    )
                if turnus is not None:
                    TurnusMembership.objects.update_or_create(
                        user=user,
                        turnus=turnus,
                        defaults={
                            "functional_role": "leitung"
                            if role == "leitung"
                            else "teamer"
                        },
                    )
                    user.profil.selected_turnus = turnus
                    user.profil.save(update_fields=["selected_turnus"])
        self.stdout.write("seed_dev_accounts PASS (3 synthetic accounts)")
