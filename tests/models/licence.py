from common.enums.countries import Countries, CountryCodes
from common.enums.interaction_id_codes import InteractionIdCodes
from common.enums.tacit_consent import TacitConsent
from faker import Faker

from models.base_factory import BaseFactory
from models.shared_models import PaymentAmount, SupportingDocumentDefinition

fake = Faker("en_GB")


class AdministrativeArea:
    def __init__(self):
        self.code = CountryCodes.ENGLAND_SCOTLAND_AND_WALES
        self.countries = [
            Countries.ENGLAND,
            Countries.SCOTLAND,
            Countries.WALES,
        ]
        self.name = ",".join(self.countries)

    def to_json(self):
        return {
            "code": self.code,
            "countries": self.countries,
            "name": self.name,
        }


class LicenceForm:
    def __init__(self):
        self.name = f"{fake.word().capitalize()} Form"
        self.sub_form = 0
        self.form_ref_number = fake.numerify(text="FORM-####")
        self.file_name = f"{fake.slug()}.pdf"
        self.file_size = fake.random_int(min=1024, max=5_000_000)
        self.form_version = 1

    def to_json(self):
        return {
            "name": self.name,
            "subForm": self.sub_form,
            "formRefNo": self.form_ref_number,
            "fileName": self.file_name,
            "fileSizeInBytes": self.file_size,
            "formVersion": self.form_version,
        }


class LicenceInteraction:
    def __init__(self):
        title = fake.sentence(nb_words=3).rstrip(".")
        self.interaction_id = InteractionIdCodes.APPLY.value
        self.interaction_sub_id = 0
        self.licence_interaction_name = f"Apply - {title}"
        self.display_title = title
        self.form = LicenceForm()
        self.sub_forms = [LicenceForm()]
        self.supporting_documents = [SupportingDocumentDefinition()]
        self.fee = PaymentAmount()
        self.fee_calculation_instructions = [fake.sentence()]
        self.default_declarations = [fake.sentence()]
        self.tacit_consent = TacitConsent.PERMITTED.value

    def to_json(self):
        return {
            "lgilId": self.interaction_id,
            "lgilSubId": self.interaction_sub_id,
            "licenceInteractionName": self.licence_interaction_name,
            "displayTitle": self.display_title,
            "form": self.form.to_json(),
            "subForms": [sub.to_json() for sub in self.sub_forms],
            "supportingDocuments": [doc.to_json() for doc in self.supporting_documents],
            "fee": self.fee.to_json(),
            "feeCalculationInstructions": self.fee_calculation_instructions,
            "defaultDeclarations": self.default_declarations,
            "tacitConsent": self.tacit_consent,
        }


class Licence:
    def __init__(self):
        self.licence_code = fake.numerify(text="####-#-#")
        self.name = fake.sentence(nb_words=4).rstrip(".")
        self.legislation_name = [f"{fake.year()} Act"]
        self.url_slug = fake.slug()
        self.local_government_service_list_id = int(fake.numerify(text="####"))
        self.administrative_area = AdministrativeArea()
        self.is_offered_by_county = False
        self.licence_interactions = [LicenceInteraction()]

    def to_json(self):
        return {
            "licenceCode": self.licence_code,
            "name": self.name,
            "legislationName": self.legislation_name,
            "urlSlug": self.url_slug,
            "lgslId": self.local_government_service_list_id,
            "administrativeArea": self.administrative_area.to_json(),
            "offeredByCounty": self.is_offered_by_county,
            "interactions": [interaction.to_json() for interaction in self.licence_interactions],
        }


class LicenceFactory(BaseFactory):
    collection_name = "elmsLicences"
    model = Licence
