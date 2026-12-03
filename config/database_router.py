class LicensifyDatabaseRouter:
    REFERENCE_MODELS = frozenset(
        {
            "department",
            "licence",
            "setting",
            "customisation",
            "authoritypaymentaccount",
            "authority",
        }
    )

    def _db_for_model_name(self, model_name: str | None) -> str:
        if model_name in self.REFERENCE_MODELS:
            return "reference"
        return "default"

    def db_for_read(self, model, **hints):
        return self._db_for_model_name(model._meta.model_name)

    def db_for_write(self, model, **hints):
        return self._db_for_model_name(model._meta.model_name)

    def allow_relation(self, obj1, obj2, **hints):
        return self._db_for_model_name(obj1._meta.model_name) == self._db_for_model_name(obj2._meta.model_name)

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if model_name is not None:
            return db == self._db_for_model_name(model_name)
        return db == "default"
