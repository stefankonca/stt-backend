from django.urls import path
from . import views

app_name = 'sttengine'

urlpatterns = [
    path('', views.index, name='index'),
    path('transcription', views.transcription, name='transcription'),
    path('transcription/answer', views.generate_answer, name='answer'),
]
