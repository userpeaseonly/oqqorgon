"""
Translation registry for django-modeltranslation.

This module registers models that need multi-language support (uz, ru, en).
When adding a new translatable model:
1. Import the model
2. Create a TranslationOptions class with `fields` tuple listing translatable fields
3. Register: translator.register(YourModel, YourModelTranslationOptions)
4. Run: python manage.py makemigrations && python manage.py migrate
"""
from modeltranslation.translator import translator, TranslationOptions

# Import models
from landing.models import ProductCategory

# Translations
class ProductCategoryTranslationOptions(TranslationOptions):
    fields = ('title', 'description')

# Register models
translator.register(ProductCategory, ProductCategoryTranslationOptions)
