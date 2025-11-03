from django.urls import path
from .views import OrganizationSignupView, InviteUserView, VerifyInviteView

urlpatterns = [
    path("signup/", OrganizationSignupView.as_view(), name="organization-signup"),
    path("invite/", InviteUserView.as_view(), name="invite-user"),
    path("verify/", VerifyInviteView.as_view(), name="verify-invite"),
]
