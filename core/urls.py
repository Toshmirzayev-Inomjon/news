from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include

from apps.news.sitemaps import NewsSitemap
from core import settings

sitemaps = {
    'news': NewsSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('',include('apps.news.urls')),
    path('accounts/', include('apps.accounts.urls')),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,  document_root= settings.MEDIA_ROOT)
