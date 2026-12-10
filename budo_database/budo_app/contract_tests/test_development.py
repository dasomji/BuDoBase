"""Contract safety: seed isolation, retained existing accounts and storage separation."""

from datetime import date
from io import StringIO
import os
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, SimpleTestCase, override_settings

from budo_app.models import Turnus, TurnusMembership


class DevAccountsTests(TestCase):
    def seed(self, **kwargs):
        call_command("seed_dev_accounts", stdout=StringIO(), **kwargs)

    @override_settings(DEBUG=False)
    def test_production_settings_refuse_seed_before_any_write(self):
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(get_user_model().objects.count(), 0)

    @override_settings(DEBUG=True)
    def test_production_environment_refuses_even_with_debug(self):
        with patch.dict(os.environ, {"DJANGO_ENVIRONMENT": "production"}):
            with self.assertRaises(CommandError):
                self.seed()
        self.assertEqual(get_user_model().objects.count(), 0)

    @override_settings(DEBUG=True)
    def test_explicit_isolated_database_is_required(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(CommandError):
                self.seed()
        self.assertEqual(get_user_model().objects.count(), 0)

    @override_settings(DEBUG=True)
    def test_idempotent_seed_preserves_role_and_membership_separation(self):
        turnus = Turnus.objects.create(turnus_nr=1, turnus_beginn=date(2026, 1, 1))
        with patch.dict(
            os.environ,
            {"DATABASE_URL": "sqlite:///:memory:", "DJANGO_ENVIRONMENT": "development"},
        ):
            self.seed(turnus_id=turnus.pk)
            self.seed(turnus_id=turnus.pk)
        User = get_user_model()
        self.assertEqual(User.objects.count(), 3)
        admin = User.objects.get(username="admin@test.com")
        user = User.objects.get(username="user@test.com")
        self.assertTrue(admin.is_staff and admin.is_superuser)
        self.assertFalse(user.is_staff or user.is_superuser)
        for account in User.objects.all():
            self.assertTrue(account.check_password("password"))
            self.assertEqual(account.profil.selected_turnus, turnus)
        self.assertEqual(
            TurnusMembership.objects.get(user=user, turnus=turnus).functional_role,
            "teamer",
        )
        self.assertEqual(
            TurnusMembership.objects.get(
                user__username="leitung@test.com", turnus=turnus
            ).functional_role,
            "leitung",
        )

    @override_settings(DEBUG=True)
    def test_conflicting_account_rolls_back_seed_without_resetting_password(self):
        User = get_user_model()
        existing = User.objects.create_user(
            username="user@test.com", email="user@test.com", password="existing"
        )
        with patch.dict(
            os.environ,
            {"DATABASE_URL": "sqlite:///:memory:", "DJANGO_ENVIRONMENT": "development"},
        ):
            with self.assertRaises(CommandError):
                self.seed()
        self.assertEqual(User.objects.count(), 1)
        existing.refresh_from_db()
        self.assertTrue(existing.check_password("existing"))


class DevelopmentStorageTests(SimpleTestCase):
    def test_fallback_storage_is_outside_checkout(self):
        from budo_database.settings.development_data import CHECKOUT, DATA_ROOT

        self.assertFalse(DATA_ROOT.is_relative_to(CHECKOUT))
        self.assertTrue(DATA_ROOT.is_absolute())

    def test_development_media_and_private_storage_share_external_root(self):
        from budo_database.settings import development
        from budo_database.settings.development_data import DATA_ROOT

        self.assertEqual(Path(development.MEDIA_ROOT), DATA_ROOT / "media")
        self.assertEqual(
            development.STORAGES["attachments"]["OPTIONS"]["location"],
            DATA_ROOT / "private-media" / "attachments",
        )
