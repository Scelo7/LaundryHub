from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required
from django.utils import timezone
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
            # Sending email to my Gmail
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
    slots = BookingSlot.objects.all()  # shows available slots
    return render(request, 'core/booking.html', {
        'slots': slots
    })


@login_required
def booking_history(request):
    history = Booking.objects.filter(user=request.user, status='Completed')
    return render(request, 'core/booking_history.html', {'history': history})


@login_required
def profile(request):
    if request.method == "POST":
        request.user.email = request.POST['email']
        request.user.save()
        messages.success(request, "Profile updated!")

    return render(request, 'core/profile.html')


@login_required
def subscribe(request):
    if request.method == "POST":
        request.user.is_subscribed = True
        request.user.subscription_date = timezone.now()
        request.user.save()
        return redirect('dashboard')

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

    return render(request, 'core/admin_dashboard.html', {
        'users': users,
        'bookings': bookings
    })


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

from django.db.models import Count

@login_required
def admin_bookings(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    bookings = Booking.objects.all()
    slots = BookingSlot.objects.annotate(
        current_count=Count('booking')
    )

    # ADD NEW SLOT
    if request.method == "POST":

        # Add Slot
        if "add_slot" in request.POST:
            slot_time = request.POST.get('slot_time')
            capacity = request.POST.get('capacity')

            BookingSlot.objects.create(
                slot_time=slot_time,
                max_capacity=capacity
            )
            return redirect('admin_bookings')

        # Update Booking Status
        if "update_status" in request.POST:
            booking_id = request.POST.get('booking_id')
            status = request.POST.get('status')
            booking = Booking.objects.get(id=booking_id)
            booking.status = status
            booking.save()
            return redirect('admin_bookings')

        # Delete Slot
        if "delete_slot" in request.POST:
            slot_id = request.POST.get('delete_slot')
            BookingSlot.objects.get(id=slot_id).delete()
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



from django.contrib.auth.forms import PasswordChangeForm

def change_password(request):
    form = PasswordChangeForm(request.user)
    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-control'})




    