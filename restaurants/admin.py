from django.contrib import admin
from .models import Restaurant, DiningTable, OpeningHours

# Register your models here.

admin.site.register(Restaurant)
admin.site.register(DiningTable)
admin.site.register(OpeningHours)
