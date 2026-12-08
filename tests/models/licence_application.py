from datetime import UTC, datetime, timedelta

from faker import Faker
from faker.generator import random

from models.base_factory import BaseFactory
from models.shared_models import PaymentAmount, SupportingDocumentDefinition

fake = Faker("en_GB")


class SupportingDocument:
    def __init__(self):
        self.file_name = f"{fake.slug()}.pdf"
        self.definition = SupportingDocumentDefinition()
        self.doc_id = fake.uuid4()
        self.virus_check_status = "CLEAN"

    def to_json(self):
        return {
            "filename": self.file_name,
            "definition": self.definition.to_json(),
            "_id": self.doc_id,
            "virusCheckStatus": self.virus_check_status,
        }


class Service:
    def __init__(self, *, licence_code: str | None = None, interaction_id: int = 1, interaction_sub_id: int = 0):
        self.licence_code = licence_code or fake.numerify(text="####-#-#")
        self.interaction_id = interaction_id
        self.interaction_sub_id = interaction_sub_id

    def to_json(self):
        return {
            "licenceCode": self.licence_code,
            "lgilId": self.interaction_id,
            "lgilSubId": self.interaction_sub_id,
        }


class ApplicationStatus:
    def __init__(self, *, is_visible_to_authorities: bool = True):
        current_time = datetime.now(UTC)
        self.is_data_available = True
        self.is_being_processed = False
        self.is_processed = True
        self.collected_by_authority = False
        self.collection_date = None
        self.is_expired = False
        self.expiry_date = current_time + timedelta(days=30)
        self.process_attempt_count = 1
        self.process_start_date = current_time
        self.is_downloaded = False
        self.download_date = None
        self.is_visible_to_authorities = is_visible_to_authorities

    def to_json(self):
        return {
            "isDataAvailable": self.is_data_available,
            "isBeingProcessed": self.is_being_processed,
            "successfullyProcessed": self.is_processed,
            "isCollectedByAuthority": self.collected_by_authority,
            "collectionDate": self.collection_date,
            "isExpired": self.is_expired,
            "expiryDate": self.expiry_date,
            "processAttemptCount": self.process_attempt_count,
            "processStartDate": self.process_start_date,
            "isDownloaded": self.is_downloaded,
            "downloadDate": self.download_date,
            "isVisibleToAuthorities": self.is_visible_to_authorities,
        }


class LicenceApplication:
    def __init__(
        self, authority: str = fake.county().lower().replace(" ", "-"), licence: str = fake.numerify(text="####-#-#")
    ):
        current_time = datetime.now(UTC)
        self.applicant_email = fake.email()
        self.authority = authority
        self.licence = licence
        self.has_supporting_documents_online = True
        self.application_pdf = SupportingDocument()
        self.service = Service(licence_code=self.licence)
        self.application_date = current_time
        self.supporting_documents = [SupportingDocument()]
        self.application_status = ApplicationStatus(is_visible_to_authorities=True)
        self.extracted_application_data = ""
        self.application_reference_number = fake.numerify(text="APP-########")
        self.authority_application_reference = ""
        self.expected_processing_date = current_time + timedelta(days=14)
        self.has_tacit_consent = False
        self.required_payment_amount = PaymentAmount()
        self.is_fee_required = False
        self.has_variable_fee = False
        self.payment_reference_id = ""
        self.application_form_metadata = {"applicantName": fake.name()}
        self.collected_by = ""
        self.under_process_by = ""

    def to_json(self):
        return {
            "applicantEmail": self.applicant_email,
            "authority": self.authority,
            "licence": self.licence,
            "supportingDocumentsOnline": self.has_supporting_documents_online,
            "applicationDocument": self.application_pdf.to_json(),
            "service": self.service.to_json(),
            "applicationDate": self.application_date,
            "applicationDocuments": [doc.to_json() for doc in self.supporting_documents],
            "status": self.application_status.to_json(),
            "applicationData": self.extracted_application_data,
            "applicationRefNo": self.application_reference_number,
            "authorityAppReference": self.authority_application_reference,
            "expectedProcessingDate": self.expected_processing_date,
            "tacitConsent": self.has_tacit_consent,
            "requiredPaymentAmount": self.required_payment_amount.to_json(),
            "isFeeRequired": self.is_fee_required,
            "isVariableFee": self.has_variable_fee,
            "paymentReferenceId": self.payment_reference_id,
            "applicationMainForm": self.application_form_metadata,
            "collectedBy": self.collected_by,
            "underProcessBy": self.under_process_by,
        }


class LicenceApplicationFactory(BaseFactory):
    collection_name = "applications"
    model = LicenceApplication

    def create_x(self, x: int, possible_licences: set[str] | None = None, **kwargs) -> list[LicenceApplication]:
        if not possible_licences:
            return super().create_x(x, **kwargs)
        licence_applications = []
        for _ in range(x):
            licence = random.choices(list(possible_licences))[0]
            licence_applications.append(self.create(licence=licence, **kwargs))
        return licence_applications
