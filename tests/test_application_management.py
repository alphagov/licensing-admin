from helpers.list_helpers import Column
from models.admin_app import AdminApp


def test_local_authority_can_view_application_list(
    admin_app: AdminApp, licence_application_factory, local_authority_factory, licence_factory
) -> None:
    # Given:
    # - The database has applications for a local authority
    test_licences = licence_factory.create_x(5)
    licence_codes = [licence.licence_code for licence in test_licences]
    test_authority = local_authority_factory.create_x(
        1, possible_licences=set(licence_codes), first_authority_has_all_licences=True
    )

    test_applications = licence_application_factory.create_x(
        10, authority=test_authority[0].url_slug, possible_licences=set(licence_codes)
    )
    # When:
    # - We log in for that local authority
    user = admin_app.login_as_local_administrator_for_authority(test_authority[0].url_slug)

    # Then
    # - The user  should see a list of applications including Applicant, Reference, Licence type, Collected, submitted
    # process by, tacit?
    admin_app.verify_login_occurred_correctly(user)
    columns = [
        Column(table_header="Applicant", db_field_name="applicant"),
        Column(table_header="Reference", db_field_name="reference"),
        Column(table_header="Licence Type", db_field_name="licence_type"),
        Column(table_header="Collected?", db_field_name="collected"),
        Column(table_header="Process By", db_field_name="process_by"),
        Column(table_header="Tacit?", db_field_name="tacit"),
    ]
    admin_app.verify_admin_data_table_matches_expected_data(
        table_test_id="applications", expected_objects=test_applications, columns=columns
    )


def test_unauthorised_user_is_redirected_to_login(admin_app: AdminApp):
    # Given:
    # - Not signed in

    # When:
    # - Try to navigate to authorities page
    admin_app.navigate_to_applications()

    # Then:
    # - Redirected to the login page
    assert "login" in admin_app.current_page_title().lower()


def test_logged_in_user_that_logs_out_is_logged_out_correctly(admin_app: AdminApp, local_authority_factory):
    # Given:
    # - User logged in to existing authority
    test_authority = local_authority_factory.create_x(1)
    user = admin_app.login_as_local_administrator_for_authority(test_authority[0].url_slug)
    # When
    # - The user signs out
    admin_app.log_out_current_user()

    # Then
    # - The user is no longer logged in to the system and has left  the applications page
    admin_app.verify_user_logged_out_and_redirected_correctly(user)
