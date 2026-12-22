from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from bookings import api as booking_api
from rooms import api as room_api

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('rooms/', include('rooms.urls')),
    path('', include('bookings.urls')),
    # REST API
    path('api/rooms/', room_api.room_list_api, name='api_rooms'),
    path('api/bookings/', booking_api.booking_list_api, name='api_bookings'),
    path('api/bookings/create/', booking_api.booking_create_api,
         name='api_booking_create'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)