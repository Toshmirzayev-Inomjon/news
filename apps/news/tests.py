import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.news.models import Category, Comment, News


TEST_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class NewsFeatureTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='ali', password='testpass123')
        self.category = Category.objects.create(name='jahon')

        image = SimpleUploadedFile(
            'test.jpg',
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x4c\x01\x00\x3b',
            content_type='image/gif',
        )
        self.news = News.objects.create(
            title='Siyosiy yangilik',
            slug='siyosiy-yangilik',
            category=self.category,
            body='Muhim xabar',
            image=image,
            status=News.Status_choices.Published,
        )

    def test_world_news_filter_by_search(self):
        response = self.client.get(reverse('world_news'), {'q': 'Siyosiy'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Siyosiy yangilik')

    def test_comment_requires_login(self):
        response = self.client.post(reverse('news_comment_add', args=[self.news.slug]), {'body': 'zor'})
        self.assertEqual(response.status_code, 302)

    def test_comment_create_for_authenticated_user(self):
        self.client.login(username='ali', password='testpass123')
        response = self.client.post(reverse('news_comment_add', args=[self.news.slug]), {'body': 'Ajoyib maqola'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Comment.objects.filter(news=self.news, user=self.user).exists())
        self.assertFalse(Comment.objects.get(news=self.news, user=self.user).is_approved)

    def test_robots_txt_available(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Sitemap: /sitemap.xml', response.content.decode())

    def test_sitemap_available(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'siyosiy-yangilik')
