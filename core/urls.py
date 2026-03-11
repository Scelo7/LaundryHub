from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [

    # Authetication
    path('', views.landing, name='landing'),
    path('contact/', views.contact_view, name='contact'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.custom_login, name='login'),
     path('change-password/', 
        auth_views.PasswordChangeView.as_view(
            template_name='core/change_password.html',
            success_url='/dashboard/'
        ), 
        name='change_password'),
    path('logout/', views.logout_view, name='logout'),


    # User Main UI
    path('dashboard/', views.dashboard, name='dashboard'),
     
    path('bookings/', views.bookings, name='bookings'),
    path('booking-history/', views.booking_history, name='booking_history'),
    path('profile/', views.profile, name='profile'),
   
    path('subscription/', views.subscription, name='subscription'),
    path('toggle-subscription/', views.toggle_subscription, name='toggle_subscription'),
    path('rate/', views.rate_service, name='rate_service'),

    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-bookings/', views.admin_bookings, name='admin_bookings'),
    path('admin-ratings/', views.admin_ratings, name='admin_ratings'),
    path('admin-booking-history/', views.admin_booking_history, name='admin_booking_history'),
]