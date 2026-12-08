import base64
import random

from faker import Faker

from models.base_factory import BaseFactory
from models.payment_accounts import AuthorityPaymentAccountFactory

fake = Faker("en_GB")


class AuthorityContactDetailsHolder:
    def __init__(self):
        fake.address()
        self.line_one = f"{fake.building_number()} {fake.street_name()}"
        self.line_two = fake.secondary_address()
        self.line_3 = ""
        self.city = fake.city()
        self.postcode = fake.postcode()
        self.phone_number = fake.phone_number()
        self.email_address = fake.email()

    def to_json(self):
        return {
            "lineOne": self.line_one,
            "lineTwo": self.line_two,
            "line3": self.line_3,
            "city": self.city,
            "postCode": self.postcode,
            "phoneNumber": self.phone_number,
            "emailAddress": self.email_address,
        }


class Licence:
    def __init__(self, licence_code: str = fake.numerify(text="####-#-#")):
        self.licence_code = licence_code
        self.offered_by_authority = True
        self.using_gov_uk = True
        self.local_authority_url = fake.url()

    def to_json(self):
        return {
            "licenceCode": self.licence_code,
            "offeredByAuthority": self.offered_by_authority,
            "usingGovUk": self.using_gov_uk,
            "localAuthorityUrl": self.local_authority_url,
        }


class LocalAuthority:
    def __init__(self, licence_codes: set[str] | None = None):
        self.agency_id = fake.random_int()
        self.authority_contact_details_holder = AuthorityContactDetailsHolder()
        self.countries = random.choice(["England", "Wales", "NI", "Scotland"])
        self.full_name = fake.unique.county()
        self.image_base_64_encoded = base64.b64encode(fake.binary(length=32)).decode("utf-8")
        self.licence_details = [Licence()] if licence_codes is None else [Licence(code) for code in licence_codes]
        self.snac_codes = fake.hexify(text="^^^^", upper=True)
        self.url_slug = self.full_name.lower().replace(" ", "-")

    def to_json(self):
        return {
            "agencyId": self.agency_id,
            "authorityContactDetailsHolder": self.authority_contact_details_holder.to_json(),
            "countries": [self.countries],
            "fullName": self.full_name,
            "imageBase64encoded": self.image_base_64_encoded,
            "licenceDetails": [details.to_json() for details in self.licence_details],
            "name": self.full_name,
            "snacCodes": [self.snac_codes],
            "urlSlug": self.url_slug,
        }


class LocalAuthorityFactory(BaseFactory[LocalAuthority]):
    collection_name = "authorities"
    model = LocalAuthority

    def __init__(self, db_url):
        super().__init__(db_url)
        self._payment_accounts = AuthorityPaymentAccountFactory(db_url)

    def create(self, **kwargs) -> LocalAuthority:
        authority = super().create(**kwargs)
        account = self._payment_accounts.create(authority_url_slug=authority.url_slug)
        authority.payment_provider = account.payment_provider
        return authority

    def create_x(
        self,
        x: int,
        possible_licences: set[str] | None = None,
        first_authority_has_all_licences: bool = False,
        **kwargs,
    ) -> list[LocalAuthority]:
        if not possible_licences:
            return super().create_x(x, **kwargs)

        local_authorities = []
        for i in range(x):
            if first_authority_has_all_licences and i == 0:
                local_authorities.append(self.create(licence_codes=possible_licences, **kwargs))

            else:  # random number of random licences
                number_of_licences_to_add = random.randint(1, len(possible_licences))
                selection_of_licences = random.choices(list(possible_licences), k=number_of_licences_to_add)
                local_authorities.append(self.create(licence_codes=selection_of_licences, **kwargs))
        return local_authorities
