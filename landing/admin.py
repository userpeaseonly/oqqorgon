from django.contrib import admin
from modeltranslation.admin import TranslationAdmin, TranslationTabularInline
from .models import ProductCategory, ProductImage, Lead, SiteSettings, Partner

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(ProductCategory)
class ProductCategoryAdmin(TranslationAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('title',)
    inlines = [ProductImageInline]

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_number', 'category_interest', 'status', 'created_at')
    list_filter = ('status', 'category_interest', 'created_at')
    search_fields = ('name', 'phone_number')
    list_editable = ('status',)

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """
    Singleton admin — hides the 'Add' button after the first record exists,
    and redirects the changelist directly to the single edit form.
    """
    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        # Redirect straight to the change form (create if missing)
        obj = SiteSettings.get()
        from django.http import HttpResponseRedirect
        from django.urls import reverse
        return HttpResponseRedirect(
            reverse('admin:landing_sitesettings_change', args=[obj.pk])
        )


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('name',)
