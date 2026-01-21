"""API routing for the ArtDealer project.

This module defines URL routing for various API sections, such as products, interiors, textures, 
orders, mailing, promocodes, and feedbacks. Each route is linked to its corresponding 
application within the `api.v1` namespace.

Attributes:
    urlpatterns (list): A list of URL patterns for different API sections.

Example:
    Access different API sections using the following URLs:
        http://localhost:8000/products/
        http://localhost:8000/interiors/
        http://localhost:8000/textures/
        http://localhost:8000/orders/
        http://localhost:8000/mailing/
        http://localhost:8000/promocodes/
        http://localhost:8000/feedbacks/
        http://localhost:8000/banners/
"""
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("products/", include("api.v1.products.urls")),
    path("interiors/", include("api.v1.interiors.urls")),
    path("textures/", include("api.v1.textures.urls")),
    path("orders/", include("api.v1.orders.urls")),
    path("mailing/", include("api.v1.mailing.urls")),
    path("promocodes/", include("api.v1.promocodes.urls")),
    path("feedbacks/", include("api.v1.feedbacks.urls")),
    path("banners/", include("api.v1.banners.urls")),
    path("examples/", include("api.v1.examples.urls")),
    path("blog/", include("api.v1.blog.urls")),
    path('summernote/', include('django_summernote.urls')),
    path("reviews/", include("api.v1.reviews.urls")),
    path("users/", include("api.v1.users.urls"))
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)