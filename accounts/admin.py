from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# Register your models here.

# User (The Model). Tells Django Admin which database table to add to the admin dashboard.
# UserAdmin (The UI & Behavior Rules). Tells Django Admin how to render the forms, password hashing, permissions, and search filters for that model.

admin.site.register(User, UserAdmin)
