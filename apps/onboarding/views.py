from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import OrganizationSignupSerializer
# from apps.users.models import User


class OrganizationSignupView(APIView):
    """Signup endpoint to register organization + admin user."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = OrganizationSignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.save()
        return Response(serializer.to_representation(data), status=status.HTTP_201_CREATED)


class InviteUserView(APIView):
    """Endpoint for org admin to invite new users via email."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not request.user.organization_id:
            return Response({"detail": "Organization not found."}, status=400)

        email = request.data.get("email")
        role_id = request.data.get("role_id")

        if not email or not role_id:
            return Response({"detail": "email and role_id are required."}, status=400)

        # TODO: Implement actual invitation logic
        # In a real-world flow, you'd generate an invite token
        # and send it via email (async)
        return Response(
            {"detail": f"Invitation sent to {email} for org {request.user.organization.name}."},
            status=status.HTTP_200_OK,
        )


class VerifyInviteView(APIView):
    """Endpoint to verify invite token."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = request.data.get("token")
        if not token:
            return Response({"detail": "Token is required."}, status=400)

        # Here you'd verify the token, get user/org info, etc.
        # TODO: Implement actual token verification logic
        return Response({"detail": "Token verified successfully."})
