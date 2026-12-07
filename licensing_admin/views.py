from common.models.authority import Authority

# needed to stop it breaking when doing select_related("payment_account"))
from common.models.authority_payment_account import AuthorityPaymentAccount  # noqa: F401
from common.models.licence_application import LicenceApplication
from django.http import HttpRequest
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from authentication.decorators import gds_admin_view, local_authority_view, public_view
from authentication.signon.signon_authorisation_code import SignonAuthorisationCode
from config import settings


@public_view
def login(request):
    return render(request, "licensing_admin/login_page.html")


@public_view
@require_GET
def signon_login(request: HttpRequest):
    return SignonAuthorisationCode.request(request)


@public_view
@require_GET
def oauth_callback(signon_auth_code_response):
    return (
        SignonAuthorisationCode(signon_auth_code_response)
        .exchange_for_signon_access_token()
        .retrieve_signon_user()
        .login()
    )


@gds_admin_view
@require_GET
def authorities_list(request):
    authorities = list(Authority.objects.select_related("payment_account"))

    return render(
        request,
        "licensing_admin/authorities_list_page.html",
        context={"authorities": authorities},
    )


@local_authority_view
@require_GET
def applications_list(request, authority_slug):
    applications = []
    # get authority
    authority = Authority.objects.get(url_slug=authority_slug)
    # get applications for that authority
    applications = LicenceApplication.objects.filter(authority=authority.url_slug)
    # either that query needs to skip expired applications or we need to ignore them here
    # fetch relevant licences in one query
    # join in memory
    return render(
        request,
        "licensing_admin/applications_list_page.html",
        context={"applications": applications},
    )


@public_view
@require_POST
def logout(request):
    request.session.flush()
    return redirect(settings.SIGNON_LOGOUT_URL)
