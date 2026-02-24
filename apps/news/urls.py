from django.urls import path
from .views import (
    new_detail,
    home_views,
    ContactPageview,
    WorldNewsView,
    NewsDeleteView,
    NewsUpdateView,
    NewsCreateView,
    add_comment,
    robots_txt,
)

urlpatterns = [
    path('', home_views, name='home_page'),
    path('news/create/', NewsCreateView.as_view(), name='news_create'),
    path('contact/', ContactPageview.as_view(), name='contact_page'),
    path('world/', WorldNewsView.as_view(), name='world_news'),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('<slug:news>/', new_detail, name='news_detail'),
    path('<slug:news>/comment/', add_comment, name='news_comment_add'),
    path('<slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),
    path('<slug>/update/', NewsUpdateView.as_view(), name='news_update'),

]
