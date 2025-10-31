from django.contrib import admin
from django.apps import apps
from .models import *  # Import all models from the current module

# Register your models here.

# Automatically register all models
app = apps.get_app_config('app')  # Replace 'your_app_name' with your app's name
for model in app.get_models():
    admin.site.register(model)
