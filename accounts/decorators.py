from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from .models import UserRole


def role_required(*allowed_roles):
    """
    Decorator to restrict access to views based on user roles.
    Usage: @role_required(UserRole.SUPER_USER, UserRole.CVO)
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please log in to access this page.')
                return redirect('accounts:login')
            
            if request.user.role in allowed_roles or request.user.is_super_user:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('accounts:dashboard')
        
        return wrapped_view
    return decorator


def super_user_required(view_func):
    """Decorator to restrict access to super users only."""
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to access this page.')
            return redirect('accounts:login')
        
        if request.user.is_super_user:
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'You do not have permission to access this page. Super user access required.')
            return redirect('accounts:dashboard')
    
    return wrapped_view

