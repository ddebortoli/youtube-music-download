import tempfile

from django.apps import apps
from django.conf import settings
from django.db import connection
import pytest


@pytest.fixture(autouse=True, scope="session")
def disable_history_model_migrations():
    for model in apps.get_models():
        if model.__name__.startswith("Historical") or model._meta.db_table == "django_admin_log":
            model._meta.managed = False
    yield


@pytest.fixture(autouse=True, scope="session")
def manage_unmanaged_models(django_db_setup, django_db_blocker):
    unmanaged_models = [model for model in apps.get_models() if not model._meta.managed]

    def create_managed_tables():
        with django_db_blocker.unblock():
            with connection.schema_editor() as schema_editor:
                for model in unmanaged_models:
                    if model._meta.db_table != "django_admin_log":
                        model._meta.managed = True
                        schema_editor.create_model(model)

    create_managed_tables()

    yield


@pytest.fixture(autouse=True)
def media_root_tmpdir():
    with tempfile.TemporaryDirectory() as tmpdir:
        settings.MEDIA_ROOT = tmpdir
        yield
