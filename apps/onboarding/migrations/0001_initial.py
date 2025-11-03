# Empty initial migration for onboarding app
# Created to satisfy django-tenants dependency check during shared migrations
# Real migrations will be created after shared migrations are applied

from django.db import migrations


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('contenttypes', '0001_initial'),  # ContentTypes exists in both schemas
    ]

    operations = [
        # Empty - actual Onboarding model migrations will be created later
    ]

