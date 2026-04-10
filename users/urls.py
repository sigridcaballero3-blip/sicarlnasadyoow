from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('middleman/dashboard/', views.middleman_dashboard, name='middleman_dashboard'),
    path('middleman/request/create/', views.create_food_request, name='create_food_request'),
    path('middleman/request/<int:request_id>/edit/', views.edit_food_request, name='edit_food_request'),
    path('middleman/request/<int:request_id>/delete/', views.delete_food_request, name='delete_food_request'),
    path('middleman/request/<int:request_id>/fulfill/', views.mark_request_fulfilled, name='mark_request_fulfilled'),
    path('donor/dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('donor/request/<int:request_id>/accept/', views.accept_food_request, name='accept_food_request'),
    path('donor/request/<int:request_id>/cancel/', views.cancel_food_request, name='cancel_food_request'),
]
