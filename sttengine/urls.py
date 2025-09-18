from django.urls import path
from django.views.generic import TemplateView

app_name = 'sttengine'

urlpatterns = [
    path('', TemplateView.as_view(template_name='sttengine/index.html'), name='index'),
]
