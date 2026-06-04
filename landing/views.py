from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.templatetags.static import static
from .models import ProductCategory, Lead, SiteSettings, Partner
from .telegram import notify_new_lead

def index(request):
    """Main landing page view"""
    categories = ProductCategory.objects.filter(is_active=True)
    partners = Partner.objects.filter(is_active=True)
    settings = SiteSettings.get()
    if settings.background_image:
        bg_url = settings.background_image.url
    else:
        bg_url = static('images/background_image.png')
    return render(
        request,
        'landing/index.html',
        {
            'categories': categories,
            'partners': partners,
            'bg_url': bg_url,
        }
    )

def category_images(request, category_id):
    """HTMX endpoint to retrieve gallery inside Alpine Modal"""
    category = get_object_or_404(ProductCategory, id=category_id, is_active=True)
    images = category.images.all()
    return render(request, 'landing/partials/gallery.html', {'category': category, 'images': images})

def submit_lead(request):
    """HTMX endpoint to handle lead form submission"""
    if request.method == 'POST':
        name = request.POST.get('name')
        phone_number = request.POST.get('phone_number')
        category_id = request.POST.get('category_interest')
        
        category = None
        if category_id:
            category = ProductCategory.objects.filter(id=category_id).first()
            
        # Create Lead
        lead = Lead.objects.create(
            name=name,
            phone_number=phone_number,
            category_interest=category
        )

        # Notify Telegram channel
        notify_new_lead(lead)
        
        return render(request, 'landing/partials/lead_success.html')
    return HttpResponse("Invalid request", status=400)

def lead_form_reset(request):
    """HTMX endpoint to reset the lead form"""
    categories = ProductCategory.objects.filter(is_active=True)
    return render(request, 'landing/partials/lead_form.html', {'categories': categories})
