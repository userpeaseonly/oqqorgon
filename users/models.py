from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from phonenumber_field.modelfields import PhoneNumberField

from .managers import CustomUserManager


class CustomUser(AbstractUser):
    username = None
    phone_number = PhoneNumberField(_("Phone number"), unique=True)
    full_name = models.CharField(_("Full name"), max_length=255, blank=True)
    
    GENDER_CHOICES = [
        ('M', _('Male')),
        ('F', _('Female')),
    ]
    gender = models.CharField(_('Gender'), max_length=1, choices=GENDER_CHOICES, blank=True)
    
    profile_picture = models.ImageField(_("Profile Picture"), upload_to='profile_pictures/', blank=True, null=True)
    face_image = models.ImageField(_("Face Image"), upload_to='face_images/', blank=True, null=True)
    instagram_username = models.CharField(_("Instagram Username"), max_length=255, blank=True)
    telegram_username = models.CharField(_("Telegram Username"), max_length=255, blank=True)
    status = models.BooleanField(_("Status"), default=True)
    is_student = models.BooleanField(_("Is Student"), default=False)
    is_teacher = models.BooleanField(_("Is Teacher"), default=False)

    telegram_chat_id = models.BigIntegerField(
        _("Telegram Chat ID"), null=True, blank=True, unique=True,
        help_text=_("Telegram chat ID linked via the bot. Used for OTP delivery.")
    )

    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")

    def __str__(self):
        return self.full_name if self.full_name else str(self.phone_number)



class Branch(models.Model):
    name = models.CharField(_("Branch Name"), max_length=255)
    short_name = models.CharField(
        _("Short Name"), max_length=10, blank=True,
        help_text=_("Abbreviated branch code used in group names, e.g. 'CHI' for Chilonzor.")
    )
    address = models.TextField(_("Address"), blank=True)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        verbose_name = _("Branch")
        verbose_name_plural = _("Branches")

    def __str__(self):
        return self.name

