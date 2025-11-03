# Root Cause Analysis: django-tenants Migration Issue

## The Problem

**Error**: `ValueError: Related model 'users.user' cannot be resolved`

## Root Cause Chain

1. **`AUTH_USER_MODEL = 'users.User'`** in `config/settings/base.py`
   - Tells Django to use `users.User` as the authentication model

2. **`users` app is in `TENANT_APPS`**
   - User model only exists in tenant schemas, not public schema

3. **Django Admin creates migrations**
   - Django admin (in `SHARED_APPS`) automatically creates permissions/contenttypes for ALL models in `INSTALLED_APPS`
   - Since `users` is in `INSTALLED_APPS` (via `TENANT_APPS`), admin tries to create permissions for `users.User`

4. **Migration validation fails**
   - When creating migrations for shared apps (`core`, `organizations`), Django validates all migration dependencies
   - Admin migrations reference `users.User` 
   - Django tries to resolve `users.User` model during migration creation
   - But `users.User` has FK to `Organization` (shared) with `related_name="+"`, and FK to `Role` (shared)
   - Django migration system can't properly resolve cross-schema relationships during migration creation

5. **django-tenants wraps `makemigrations`**
   - django-tenants intercepts `makemigrations` command
   - It validates ALL apps' migrations, even when specifying only certain apps
   - This causes the cross-schema resolution issue

## Why This Happens

- Django admin's permission system expects the User model to exist in the same schema where admin runs
- With django-tenants, admin runs in public schema, but User exists only in tenant schemas
- Django's migration system tries to resolve all model references during migration creation
- Cross-schema FKs (even with `related_name="+"`) cause resolution issues

## Solutions Attempted

1. ✅ Changed FK imports to string references (`"organizations.Organization"`)
2. ✅ Disabled `related_name` on cross-schema FKs (`related_name="+"`)
3. ✅ Created empty migrations for tenant apps
4. ❌ Still fails because Django admin tries to create permissions during migration creation

## Next Steps / Solutions

### Option 1: Exclude Admin from Shared Migrations (Temporary)
- Remove `django.contrib.admin` from `SHARED_APPS` during initial migration
- Add it back after shared migrations are complete

### Option 2: Configure Admin to Skip User Permissions
- Override Django admin's permission creation to skip User model in public schema

### Option 3: Separate Platform User Model
- Create a separate User model in `SHARED_APPS` for platform admins
- Keep tenant users in `TENANT_APPS`

### Option 4: Manual Migration Strategy
- Disable django-tenants wrapping temporarily
- Create migrations manually
- Re-enable after setup

