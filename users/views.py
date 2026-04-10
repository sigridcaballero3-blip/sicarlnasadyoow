from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .forms import UserRegistrationForm, UserLoginForm, FoodRequestForm
from .models import UserProfile, FoodRequest, Notification


@require_http_methods(["GET", "POST"])
def register(request):
    """Handle user registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role')
            
            # Create or update UserProfile with approval status
            is_approved = True  # Default for donors
            if role == 'middleman':
                is_approved = False  # Middlemen need admin approval
            
            user_profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': role,
                    'is_approved': is_approved
                }
            )
            
            # If profile already existed, update it
            if not created:
                user_profile.role = role
                user_profile.is_approved = is_approved
                user_profile.save()
            
            if role == 'middleman':
                messages.success(request, 'Account created successfully! Your account is pending admin approval. You will be notified once approved.')
            else:
                messages.success(request, 'Account created successfully! Please log in with your credentials.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'users/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def user_login(request):
    """Handle user login"""
    if request.user.is_authenticated:
        # Redirect based on user role
        try:
            user_profile = request.user.userprofile
            # Check if middleman is approved
            if user_profile.role == 'middleman' and not user_profile.is_approved:
                messages.error(request, 'Your account is pending admin approval. Please wait for approval before accessing the dashboard.')
                logout(request)
                return redirect('login')
            
            if user_profile.role == 'middleman':
                return redirect('middleman_dashboard')
            elif user_profile.role == 'donor':
                return redirect('donor_dashboard')
            else:
                return redirect('home')
        except UserProfile.DoesNotExist:
            return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            selected_role = form.cleaned_data.get('role')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                # Check if user's profile role matches selected role
                try:
                    user_profile = user.userprofile
                    if user_profile.role == selected_role:
                        # Check if middleman is approved
                        if user_profile.role == 'middleman' and not user_profile.is_approved:
                            messages.error(request, 'Your account is pending admin approval. Please wait for approval before logging in.')
                            return redirect('login')
                        
                        login(request, user)
                        messages.success(request, f'Welcome back, {user.username}!')
                        
                        # Redirect based on user role
                        if user_profile.role == 'middleman':
                            return redirect('middleman_dashboard')
                        elif user_profile.role == 'donor':
                            return redirect('donor_dashboard')
                        else:
                            return redirect('home')
                    else:
                        messages.error(request, f'Invalid role selected for this account. You are registered as a {user_profile.get_role_display()}.')
                except UserProfile.DoesNotExist:
                    messages.error(request, 'User profile not found. Please contact support.')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'users/login.html', {'form': form})


@login_required(login_url='login')
@require_http_methods(["GET"])
def user_logout(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


def home(request):
    """Home page view"""
    context = {
        'total_users': User.objects.count(),
    }
    return render(request, 'users/home.html', context)





@login_required(login_url='login')
def middleman_dashboard(request):
    """Middleman landing page with request management"""
    try:
        user_profile = request.user.userprofile
        if user_profile.role != 'middleman':
            messages.error(request, 'You are not authorized to access this page.')
            return redirect('home')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('home')
    
    # Get all food requests for this middleman
    all_requests = FoodRequest.objects.filter(middleman=request.user)
    search_query = request.GET.get('search', '').strip()
    selected_status = request.GET.get('status', '')
    selected_disaster = request.GET.get('type_of_disaster', '')

    requests = all_requests
    if search_query:
        requests = requests.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(phone_number__icontains=search_query)
        )
    if selected_status:
        requests = requests.filter(status=selected_status)
    if selected_disaster:
        requests = requests.filter(type_of_disaster=selected_disaster)

    context = {
        'requests': requests,
        'filtered_count': requests.count(),
        'total_requests': all_requests.count(),
        'processing_requests': all_requests.filter(status='processing').count(),
        'pending_requests': all_requests.filter(status='pending').count(),
        'fulfilled_requests': all_requests.filter(status='fulfilled').count(),
        'search_query': search_query,
        'selected_status': selected_status,
        'selected_disaster': selected_disaster,
        'status_choices': FoodRequest.STATUS_CHOICES,
        'disaster_choices': FoodRequest.DISASTER_CHOICES,
    }
    
    return render(request, 'users/middleman_dashboard.html', context)


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def create_food_request(request):
    """Create a new food request"""
    try:
        user_profile = request.user.userprofile
        if user_profile.role != 'middleman':
            messages.error(request, 'Only middlemen can create food requests.')
            return redirect('home')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('home')
    
    if request.method == 'POST':
        form = FoodRequestForm(request.POST)
        if form.is_valid():
            food_request = form.save(commit=False)
            food_request.middleman = request.user
            food_request.quantity = 0
            food_request.status = 'processing'
            food_request.save()
            messages.success(request, 'Food request created successfully!')
            return redirect('middleman_dashboard')
    else:
        form = FoodRequestForm()
    
    return render(request, 'users/create_food_request.html', {'form': form})


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def edit_food_request(request, request_id):
    """Edit an existing food request"""
    food_request = get_object_or_404(FoodRequest, id=request_id)
    
    # Check if user is the middleman who created this request
    if food_request.middleman != request.user:
        messages.error(request, 'You are not authorized to edit this request.')
        return redirect('middleman_dashboard')
    
    if request.method == 'POST':
        form = FoodRequestForm(request.POST, instance=food_request)
        if form.is_valid():
            form.save()
            messages.success(request, 'Food request updated successfully!')
            return redirect('middleman_dashboard')
    else:
        form = FoodRequestForm(instance=food_request)
    
    return render(request, 'users/edit_food_request.html', {'form': form, 'request': food_request})


@login_required(login_url='login')
@require_http_methods(["POST"])
def delete_food_request(request, request_id):
    """Delete a food request"""
    food_request = get_object_or_404(FoodRequest, id=request_id)
    
    # Check if user is the middleman who created this request
    if food_request.middleman != request.user:
        messages.error(request, 'You are not authorized to delete this request.')
        return redirect('middleman_dashboard')
    
    food_request.delete()
    messages.success(request, 'Food request deleted successfully!')
    return redirect('middleman_dashboard')


@login_required(login_url='login')
def donor_dashboard(request):
    """Donor landing page with request viewing and acceptance"""
    try:
        user_profile = request.user.userprofile
        if user_profile.role != 'donor':
            messages.error(request, 'You are not authorized to access this page.')
            return redirect('home')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('home')
    
    # Get all processing food requests ready for donor acceptance
    pending_requests = FoodRequest.objects.filter(status='processing')
    
    # Get requests accepted by this donor and apply filters
    accepted_query = request.GET.get('accepted_search', '').strip()
    accepted_status = request.GET.get('accepted_status', '')
    accepted_disaster = request.GET.get('accepted_disaster', '')

    accepted_requests = FoodRequest.objects.filter(donor=request.user)
    if accepted_query:
        accepted_requests = accepted_requests.filter(
            Q(title__icontains=accepted_query) |
            Q(description__icontains=accepted_query) |
            Q(phone_number__icontains=accepted_query)
        )
    if accepted_status:
        accepted_requests = accepted_requests.filter(status=accepted_status)
    if accepted_disaster:
        accepted_requests = accepted_requests.filter(type_of_disaster=accepted_disaster)
    
    context = {
        'pending_requests': pending_requests,
        'accepted_requests': accepted_requests,
        'total_pending': pending_requests.count(),
        'total_accepted': accepted_requests.count(),
        'accepted_filtered_count': accepted_requests.count(),
        'accepted_total_count': FoodRequest.objects.filter(donor=request.user).count(),
        'accepted_search_query': accepted_query,
        'accepted_status': accepted_status,
        'accepted_disaster': accepted_disaster,
        'status_choices': FoodRequest.STATUS_CHOICES,
        'disaster_choices': FoodRequest.DISASTER_CHOICES,
    }
    
    return render(request, 'users/donor_dashboard.html', context)


@login_required(login_url='login')
@require_http_methods(["POST"])
def accept_food_request(request, request_id):
    """Accept a food request"""
    try:
        user_profile = request.user.userprofile
        if user_profile.role != 'donor':
            messages.error(request, 'Only donors can accept requests.')
            return redirect('home')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('home')
    
    food_request = get_object_or_404(FoodRequest, id=request_id)
    
    # Check if request is still processing
    if food_request.status != 'processing':
        messages.error(request, 'This request is no longer available.')
        return redirect('donor_dashboard')
    
    # Check if request is already accepted by someone else
    if food_request.donor and food_request.donor != request.user:
        messages.error(request, 'This request has already been accepted by another donor.')
        return redirect('donor_dashboard')
    
    # Accept the request and move it to pending for fulfillment
    food_request.donor = request.user
    food_request.status = 'pending'
    food_request.save()

    # Notify the middleman that their request was accepted
    Notification.objects.create(
        recipient=food_request.middleman,
        food_request=food_request,
        notification_type='request_accepted',
        donor=request.user,
        message=f'Your request "{food_request.title}" was accepted by {request.user.username}.'
    )
    
    messages.success(request, f'You have successfully accepted the request: {food_request.title}')
    return redirect('donor_dashboard')


@login_required(login_url='login')
@require_http_methods(["POST"])
def mark_request_fulfilled(request, request_id):
    food_request = get_object_or_404(FoodRequest, id=request_id)
    if food_request.middleman != request.user:
        messages.error(request, 'You are not authorized to update this request.')
        return redirect('middleman_dashboard')

    if food_request.status != 'pending':
        messages.error(request, 'Only accepted requests can be marked as fulfilled.')
        return redirect('middleman_dashboard')

    food_request.status = 'fulfilled'
    food_request.save()
    messages.success(request, f'Request "{food_request.title}" has been marked as fulfilled.')
    return redirect('middleman_dashboard')


@login_required(login_url='login')
@require_http_methods(["POST"])
def cancel_food_request(request, request_id):
    """Cancel a food request"""
    try:
        user_profile = request.user.userprofile
        if user_profile.role != 'donor':
            messages.error(request, 'Only donors can cancel requests.')
            return redirect('home')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found.')
        return redirect('home')

    food_request = get_object_or_404(FoodRequest, id=request_id)

    # Donor can only cancel if request is pending or accepted by them
    if food_request.status not in ['processing', 'pending', 'fulfilled']:
        messages.error(request, 'This request cannot be cancelled.')
        return redirect('donor_dashboard')

    if food_request.status == 'fulfilled' and food_request.donor != request.user:
        messages.error(request, 'You cannot cancel a request accepted by another donor.')
        return redirect('donor_dashboard')

    food_request.status = 'cancelled'
    food_request.donor = None
    food_request.save()

    messages.success(request, f'Request {food_request.title} has been cancelled.')
    return redirect('donor_dashboard')

