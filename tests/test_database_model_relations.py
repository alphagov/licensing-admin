# ruff: noqa: E402, F401
from test_environment import setup_django

setup_django()

from common.models import (
    audit,
    authority,
    authority_payment_account,
    department,
    eula,
    interaction_customisation,
    licence,
    licence_application,
    payment,
    payment_record,
    setting,
    shared_models,
)
from common.models.authority import Authority
from django.apps import apps
from django.db import models

from config.database_router import LicensifyDatabaseRouter


def find_cross_db_relations(models_to_check, router=None):
    router = router or LicensifyDatabaseRouter()
    return [
        f"{model.__name__}.{field.name} ({src_db}) -> {field.related_model.__name__} ({target_db})"
        for model in models_to_check
        for src_db in [router.db_for_read(model)]
        for field in model._meta.get_fields()
        if field.is_relation and getattr(field, "related_model", None)
        for target_db in [router.db_for_read(field.related_model)]
        if src_db != target_db
    ]


def test_no_cross_database_model_relations():
    models = list(apps.get_models())
    assert len(models) > 1  # if it's only one it's probably failed to find common modules

    violations = find_cross_db_relations(models)
    assert not violations, "Cross-database relations break MongoDB/DocumentDB joins:\n  - " + "\n  - ".join(violations)


def test_cross_database_relation_is_detected():
    class TempCrossDbCheckModel(models.Model):
        temp_authority = models.ForeignKey(Authority, on_delete=models.DO_NOTHING, null=True)

        class Meta:
            app_label = "common"

        def __str__(self):
            return "ruff, shush"

    try:
        violations = find_cross_db_relations([TempCrossDbCheckModel])
        assert any("temp_authority" in v for v in violations)
    finally:
        apps.all_models["common"].pop("tempcrossdbcheckmodel", None)
        apps.clear_cache()
