from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate,login, logout
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.conf import settings
from django.db import IntegrityError
from django.utils import timezone
from django.db.models import Count
from .models import *
from django.contrib import messages


def landing(request):
    return render(request, 'core/landing.html')



# USER VIEWS
def contact_view(request):
    success = None
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")
        
        full_message = f"Message from {name} <{email}>:\n\n{message}"
        
        try:
            
            send_mail(
                subject,
                full_message,
                settings.DEFAULT_FROM_EMAIL,  
                ['sicelozulu711@gmail.com'],  
                fail_silently=False,
            )
            success = "Your message has been sent successfully!"
        except Exception as e:
            success = f"Error sending email: {str(e)}"

    return render(request, "core/contact.html", {"success": success})


def signup(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        try:
            user = CustomUser.objects.create(
                username=username,
                email=email,
                password=make_password(password)
            )
            login(request, user)
            return redirect('dashboard')
        except IntegrityError:
            messages.error(request, "Username already exists.")

    return render(request, 'core/signup.html')

def logout_view(request):
    logout(request)
    return redirect('landing')


@login_required
def dashboard(request):
    bookings = Booking.objects.filter(user=request.user, status__in=['Pending', 'Washing'])
    return render(request, 'core/dashboard.html', {'bookings': bookings})


@login_required
def bookings(request):
    slots = BookingSlot.objects.all()

    if request.method == "POST":
        slot_id = request.POST['slot']
        slot = BookingSlot.objects.get(id=slot_id)

        Booking.objects.create(
            user=request.user,
            slot=slot,
            priority=request.user.is_subscribed
        )

        messages.success(request, "Booking created successfully!")
        return redirect('dashboard')

    return render(request, 'core/bookings.html', {'slots': slots})




@login_required
def booking(request):
    slots = BookingSlot.objects.all()  
    return render(request, 'core/booking.html', {
        'slots': slots
    })


@login_required
def booking_history(request):
    history = Booking.objects.filter(user=request.user, status='Completed')
    return render(request, 'core/booking_history.html', {'history': history})


@login_required
def subscription(request):
    return render(request, 'core/subscription.html')


@login_required
def profile(request):
    if request.method == "POST":
        request.user.email = request.POST['email']
        request.user.save()
        messages.success(request, "Profile updated!")

    return render(request, 'core/profile.html')

@login_required
def toggle_subscription(request):
    if request.method == "POST":
        user = request.user
        if not user.is_subscribed:
            
            user.is_subscribed = True
            user.subscription_date = timezone.now()
            user.save()
            messages.success(request, "You are now subscribed!")
        else:
            
            user.is_subscribed = False
            user.subscription_date = None
            user.save()
            messages.info(request, "You have unsubscribed.")
    return redirect('dashboard')


@login_required
def rate_service(request):
    if request.method == "POST":
        stars = request.POST['stars']
        comment = request.POST['comment']

        Rating.objects.create(
            user=request.user,
            stars=stars,
            comment=comment
        )
        return redirect('dashboard')

    return render(request, 'core/rate.html')



# ADMIN VIEWS
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    users = CustomUser.objects.all()
    bookings = Booking.objects.all()
    slots = BookingSlot.objects.all()
    ratings = Rating.objects.all()

    
    recent_bookings = Booking.objects.select_related('user','slot').order_by('-id')[:5]
    latest_users = CustomUser.objects.order_by('-date_joined')[:5]

    
    completed_bookings = Booking.objects.filter(status='Completed').count()
    pending_bookings = Booking.objects.filter(status='Pending').count()
    washing_bookings = Booking.objects.filter(status='Washing').count()

    context = {
        'users': users,
        'bookings': bookings,
        'slots': slots,
        'ratings': ratings,
        'recent_bookings': recent_bookings,
        'latest_users': latest_users,
        'completed_bookings': completed_bookings,
        'pending_bookings': pending_bookings,
        'washing_bookings': washing_bookings,
    }

    return render(request, 'core/admin_dashboard.html', context)

@login_required
def admin_users(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    users = CustomUser.objects.all()

    if request.method == "POST":
        user_id = request.POST.get('delete_user')
        user = CustomUser.objects.get(id=user_id)
        user.delete()
        return redirect('admin_users')

    return render(request, 'core/admin_users.html', {'users': users})



@login_required
def admin_bookings(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    bookings = Booking.objects.all()
    slots = BookingSlot.objects.annotate(current_count=Count('booking'))

    if request.method == "POST":

        
        if "add_slot" in request.POST:
            slot_time = request.POST.get('slot_time')
            capacity = request.POST.get('capacity')
            BookingSlot.objects.create(slot_time=slot_time, max_capacity=capacity)
            return redirect('admin_bookings')

        # Individual booking status update
        if "update_status" in request.POST:
            booking_id = request.POST.get('booking_id')
            status = request.POST.get('status')
            booking = Booking.objects.get(id=booking_id)
            booking.status = status
            booking.save()
            return redirect('admin_bookings')

        
        if "delete_slot" in request.POST:
            slot_id = request.POST.get('delete_slot')
            BookingSlot.objects.get(id=slot_id).delete()
            return redirect('admin_bookings')

        # BULK STATUS UPDATE
        if "update_selected" in request.POST:
            selected_ids = request.POST.getlist('selected_bookings')
            new_status = request.POST.get('bulk_status')
            Booking.objects.filter(id__in=selected_ids).update(status=new_status)
            return redirect('admin_bookings')

    return render(request, 'core/admin_bookings.html', {
        'bookings': bookings,
        'slots': slots
    })

    
@login_required
def admin_ratings(request):
    ratings = Rating.objects.all()
    return render(request, 'core/admin_ratings.html', {'ratings': ratings})



@login_required
def admin_booking_history(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    history = Booking.objects.filter(status='Completed')
    return render(request, 'core/admin_booking_history.html', {'history': history})


def custom_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_superuser or user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'core/login.html')





    