from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class SiteSettings(models.Model):
    """
    Singleton model for site-wide settings editable from the admin panel.
    Only one row should ever exist (enforced via save()).
    """
    background_image = models.ImageField(
        upload_to='site/',
        verbose_name="Landing Page Background Image",
        help_text="Replaces the default background image across all page sections.",
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site Settings"

    def save(self, *args, **kwargs):
        # Enforce singleton: always use pk=1
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(pk=1, defaults={"background_image": ""})
        return obj


class ProductCategory(models.Model):
    title = models.CharField(max_length=255, verbose_name="Category Title")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    cover_image = models.ImageField(upload_to='categories/covers/', verbose_name="Cover Image")
    order = models.PositiveIntegerField(default=0, verbose_name="Display Order")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        ordering = ['order']
        verbose_name = "Product Category"
        verbose_name_plural = "Product Categories"

    def __str__(self):
        return self.title

class ProductImage(models.Model):
    category = models.ForeignKey(ProductCategory, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='categories/gallery/', verbose_name="Image")
    alt_text = models.CharField(max_length=255, blank=True, null=True, verbose_name="Alt Text")
    order = models.PositiveIntegerField(default=0, verbose_name="Display Order")

    class Meta:
        ordering = ['order']
        verbose_name = "Product Image"
        verbose_name_plural = "Product Images"

    def __str__(self):
        return f"Image for {self.category.title}"

class Lead(models.Model):
    STATUS_CHOICES = (
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('converted', 'Converted'),
        ('dismissed', 'Dismissed'),
    )

    name = models.CharField(max_length=255, verbose_name="Client Name")
    phone_number = PhoneNumberField(region="UZ", verbose_name="Phone Number")
    category_interest = models.ForeignKey(ProductCategory, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Interested In")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Lead"
        verbose_name_plural = "Leads"

    def __str__(self):
        return f"{self.name} - {self.phone_number}"


class Partner(models.Model):
    name = models.CharField(max_length=255, verbose_name="Partner Name")
    logo = models.ImageField(upload_to='partners/', verbose_name="Partner Logo")
    website = models.URLField(blank=True, null=True, verbose_name="Website")
    order = models.PositiveIntegerField(default=0, verbose_name="Display Order")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")

    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Partner"
        verbose_name_plural = "Partners"

    def __str__(self):
        return self.name
