from faker import Faker

fake = Faker("en_GB")


class SupportingDocumentDefinition:
    def __init__(
        self,
        *,
        name: str | None = None,
        description: str = "",
        is_mandatory: bool = False,
    ):
        self.name = name or fake.sentence(nb_words=3).rstrip(".")
        self.description = description
        self.is_mandatory = is_mandatory

    def to_json(self):
        return {
            "name": self.name,
            "description": self.description,
            "isMandatory": self.is_mandatory,
        }


class PaymentAmount:
    def __init__(self, *, pence: int = 0):
        self.pence = pence

    @property
    def format_to_string_in_pounds(self) -> str:
        pounds = float(self.pence) / 100.0
        return f"{pounds:.2f}"

    def to_json(self):
        return {
            "pence": self.pence,
        }
