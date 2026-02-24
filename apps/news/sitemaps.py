from django.contrib.sitemaps import Sitemap

from apps.news.models import News


class NewsSitemap(Sitemap):
    changefreq = 'daily'
    priority = 0.7

    def items(self):
        return News.published.all()

    def lastmod(self, obj):
        return obj.updated_at
