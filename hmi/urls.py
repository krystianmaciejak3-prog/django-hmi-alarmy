from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('potwierdz/<str:alarm_id>/', views.confirm_alarm, name='confirm_alarm'),
]