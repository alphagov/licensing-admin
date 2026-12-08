from collections.abc import Generator, Iterator

import docker
import pytest
from models.licence import LicenceFactory
from models.licence_application import LicenceApplicationFactory

pytest.register_assert_rewrite("models.admin_app")
from models.admin_app import AdminApp
from models.gov_uk_signon_mock import GovUkSignonMock
from models.local_authority import LocalAuthorityFactory
from playwright.sync_api import Page
from test_environment import test_env
from testcontainers.compose import DockerCompose


@pytest.fixture(autouse=True)
def set_playwright_timeout(page: Page):
    # Action timeout (click, fill, wait_for_selector, etc.) in milliseconds
    page.set_default_timeout(8000)


@pytest.fixture(scope="session")
def test_environment() -> Iterator[DockerCompose]:
    with DockerCompose(context="tests", compose_file_name="docker-compose.test.yml", wait=True, build=True) as compose:
        yield compose


@pytest.fixture
def admin_app(test_environment: DockerCompose, page: Page, govuk_signon_mock: GovUkSignonMock) -> AdminApp:
    return AdminApp(page, f"http://localhost:{test_environment.get_service_port('django', 8000)}", govuk_signon_mock)


@pytest.fixture(scope="session")
def govuk_signon_mock(test_environment: DockerCompose) -> GovUkSignonMock:
    return GovUkSignonMock("localhost", test_environment.get_service_port("mockserver", 1080))


@pytest.fixture(scope="session")
def document_db_url_ref_data(test_environment: DockerCompose) -> str:
    host_port = test_environment.get_service_port("document_db", 10260)
    creds = f"{test_env['DOCUMENTDB_USER']}:{test_env['DOCUMENTDB_PASSWORD']}"
    return f"mongodb://{creds}@localhost:{host_port}/licensify-refdata?authSource=admin"


@pytest.fixture(scope="session")
def document_db_url_personal_data(test_environment: DockerCompose) -> str:
    host_port = test_environment.get_service_port("document_db", 10260)
    creds = f"{test_env['DOCUMENTDB_USER']}:{test_env['DOCUMENTDB_PASSWORD']}"
    return f"mongodb://{creds}@localhost:{host_port}/licensify?authSource=admin"


@pytest.fixture(scope="function")
def local_authority_factory(document_db_url_ref_data: str) -> Generator[LocalAuthorityFactory]:
    with LocalAuthorityFactory(document_db_url_ref_data) as factory:
        yield factory


@pytest.fixture(scope="function")
def licence_application_factory(document_db_url_personal_data: str) -> Generator[LicenceApplicationFactory]:
    with LicenceApplicationFactory(document_db_url_personal_data) as factory:
        yield factory


@pytest.fixture(scope="function")
def licence_factory(document_db_url_ref_data: str) -> Generator[LicenceApplicationFactory]:
    with LicenceFactory(document_db_url_ref_data) as factory:
        yield factory


# django test logs only (no postgres/startup spam, debugging a normal test)
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        client = docker.from_env()
        containers = client.containers.list(
            filters={"label": ["com.docker.compose.project", "com.docker.compose.service=django"]}
        )
        for container in containers:
            raw_logs = container.logs(since=int(call.start)).decode("utf-8")
            clean_logs = "\n".join(line for line in raw_logs.splitlines() if "cron job" not in line)
            print(f"\n--- Logs: {container.name} ---")  # noqa: T201
            print(clean_logs)  # noqa: T201


#
# # full stack history (probably debugging the test setup)
# @pytest.hookimpl(hookwrapper=True)
# def pytest_runtest_makereport(item, call):
#     outcome = yield
#     report = outcome.get_result()
#
#     if report.when == "call" and report.failed:
#         client = docker.from_env()
#
#         containers = client.containers.list(filters={"label": "com.docker.compose.project"})
#
#         for container in containers:
#             print(f"\n--- Logs: {container.name} ---")
#             print(container.logs().decode("utf-8"))
