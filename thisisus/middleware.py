from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import Resolver404, resolve, reverse
from django.utils.deprecation import MiddlewareMixin


class AppAccessMiddleware(MiddlewareMixin):
    AUTH_URL_NAMES = {"login", "logout", "logout_confirm"}
    JOHN_URL_PREFIX = "/john/"
    JOHN_NON_ADMIN_URL_NAMES = {
        "bill_list",
        "paid_bills",
        "bill_create",
        "bill_detail",
        "bill_edit",
        "pay_bill",
        "bill_delete",
    }

    def process_request(self, request):
        static_url = urlsplit(settings.STATIC_URL).path
        static_prefix = f"/{static_url.strip('/')}/" if static_url else ""
        if static_prefix and request.path_info.startswith(static_prefix):
            return None

        try:
            match = resolve(request.path_info)
        except Resolver404:
            match = None

        url_name = match.url_name if match else None
        is_john_app = (
            (match is not None and "john" in match.namespaces)
            or request.path_info == self.JOHN_URL_PREFIX.rstrip("/")
            or request.path_info.startswith(self.JOHN_URL_PREFIX)
        )

        if not request.user.is_authenticated:
            if url_name == "login":
                return None
            return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)

        is_john_admin = (
            request.user.is_staff and request.user.get_username() != "Uschi"
        )
        if (
            is_john_app
            and not is_john_admin
            and url_name not in self.JOHN_NON_ADMIN_URL_NAMES
        ):
            return HttpResponseForbidden()

        is_uschi = request.user.get_username() == "Uschi"
        if is_john_app:
            return None

        if is_uschi:
            if url_name in self.AUTH_URL_NAMES:
                return None
            if request.path_info == "/":
                return redirect(reverse("john:bill_list"))
            return HttpResponseForbidden()

        return None
