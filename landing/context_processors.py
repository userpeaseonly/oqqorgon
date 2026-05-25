from .models import SiteSettings


def site_settings(request):
    """Injects the SiteSettings singleton into every template context."""
    return {"site_settings": SiteSettings.get()}
