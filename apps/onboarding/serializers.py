from rest_framework import serializers
from apps.organizations.models import Organization
from apps.users.models import User, Role


class OrganizationSignupSerializer(serializers.Serializer):
    organization_name = serializers.CharField(max_length=255)
    admin_email = serializers.EmailField()
    admin_password = serializers.CharField(write_only=True)
    admin_first_name = serializers.CharField(max_length=100)
    admin_last_name = serializers.CharField(max_length=100)
    admin_phone = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def create(self, validated_data):
        from django.db import transaction

        with transaction.atomic():
            # Create organization
            org = Organization.objects.create(name=validated_data["organization_name"])

            # Get or create admin role
            role, _ = Role.objects.get_or_create(name="Admin")

            # Create organization admin user
            user = User.objects.create_user(
                email=validated_data["admin_email"],
                password=validated_data["admin_password"],
                first_name=validated_data["admin_first_name"],
                last_name=validated_data["admin_last_name"],
                phone=validated_data.get("admin_phone"),
                organization=org,
                role=role,
            )

            return {"organization": org, "admin": user}

    def to_representation(self, instance):
        org = instance["organization"]
        user = instance["admin"]
        return {
            "organization": {"id": org.id, "name": org.name},
            "admin_user": {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
            },
        }
