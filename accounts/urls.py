from django.urls import path
from . import views

urlpatterns = [
    path('auth/signup/', views.signup_view, name='signup_view'),
    path('auth/login/', views.login_view, name='login_view'),
    path('org/create/', views.create_organization, name='create_organization'),
]