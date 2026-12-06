from django.contrib.auth.views import LoginView
from django.urls import reverse


class UserAwareLoginView(LoginView):
    def get_success_url(self):
        if self.request.user.get_username() == "Uschi":
            destination = "john:dashboard" if self.request.user.is_staff else "john:bill_list"
            return reverse(destination)
        return super().get_success_url()
