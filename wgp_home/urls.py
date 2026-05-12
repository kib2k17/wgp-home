"""
URL configuration for wgp_home project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Include accounts URLs first (includes /administrator/ routes)
    path('', include('accounts.urls')),
    # Other app URLs
    path('beneficiaries/', include('beneficiaries.urls')),
    path('compliance/', include('compliance.urls')),
    path('community-engagement/', include('community_engagement.urls')),
    path('retail/', include('retail.urls')),
    path('grievances/', include('grievances.urls')),
    path('social-welfare/', include('social_welfare.urls')),
]

# Only enable Django admin in development (DEBUG=True)
# In production, use the custom admin interface at /administrator/
if settings.DEBUG:
    urlpatterns += [
        path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
