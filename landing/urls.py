from django.urls import path
from . import views

app_name = 'landing'

urlpatterns = [
    path('', views.index, name='index'),
    path('category/<int:category_id>/images/', views.category_images, name='category_images'),
    path('submit-lead/', views.submit_lead, name='submit_lead'),
    path('lead-form-reset/', views.lead_form_reset, name='lead_form_reset'),
]
