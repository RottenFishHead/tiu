from django.contrib.auth.views import LoginView
from django.urls import reverse


class UserAwareLoginView(LoginView):
    def get_success_url(self):
        if self.request.user.get_username() == "Uschi":
            return reverse("john:dashboard")
        return super().get_success_url()
