from django.contrib import admin
from django.urls import include, path

app_name='sttengine'

urlpatterns = [
    path('', include('sttengine/index.html')),
]
