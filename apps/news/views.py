from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, UpdateView, DeleteView, CreateView

from apps.news.forms import ContactForm, CommentForm
from apps.news.models import News, Category


def home_views(request):
    categories = Category.objects.all()
    news = News.published.all().order_by('-publish_time')
    jahon_news = News.published.filter(category__name='jahon').order_by('-publish_time')

    home1_news = News.published.first()

    context = {
        'categories': categories,
        'news': news,
        'jahon_news': jahon_news,
        'home1_news': home1_news,
    }

    return render(request, 'index.html', context)


class ContactPageview(TemplateView):
    template_name = 'contact.html'

    def get(self, request, *args, **kwargs):
        form = ContactForm()
        context = {'form': form}
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        form = ContactForm(request.POST)
        if request.method == 'POST' and form.is_valid():
            form.save()
            context = {'form': form}
            return render(request, self.template_name, context)


def new_detail(request, news):
    news_item = get_object_or_404(News, slug=news)
    comments = news_item.comments.filter(is_approved=True).select_related('user')

    context = {
        'news': news_item,
        'comments': comments,
        'comment_form': CommentForm(),
    }
    return render(request, 'detail.html', context)


@login_required
def add_comment(request, news):
    news_item = get_object_or_404(News, slug=news)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.news = news_item
            comment.save()

    return redirect(news_item.get_absolute_url())


class WorldNewsView(ListView):
    model = News
    template_name = 'world_news.html'
    context_object_name = 'world_news'
    paginate_by = 9

    def get_queryset(self):
        queryset = News.published.filter(category__name='jahon').order_by('-publish_time')

        q = self.request.GET.get('q', '').strip()
        category = self.request.GET.get('category', '').strip()
        date_from = self.request.GET.get('date_from', '').strip()
        date_to = self.request.GET.get('date_to', '').strip()

        if q:
            queryset = queryset.filter(Q(title__icontains=q) | Q(body__icontains=q))
        if category:
            queryset = queryset.filter(category__name__icontains=category)
        if date_from:
            queryset = queryset.filter(publish_time__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(publish_time__date__lte=date_to)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filters'] = {
            'q': self.request.GET.get('q', ''),
            'category': self.request.GET.get('category', ''),
            'date_from': self.request.GET.get('date_from', ''),
            'date_to': self.request.GET.get('date_to', ''),
        }
        return context


class NewsUpdateView(UpdateView):
    model = News
    template_name = 'crud/news_edit.html'
    fields = ('title', 'category', 'body', 'image', 'status')


class NewsDeleteView(DeleteView):
    model = News
    template_name = 'crud/news_delete.html'
    success_url = reverse_lazy('home_page')


class NewsCreateView(CreateView):
    model = News
    template_name = 'crud/news_create.html'
    fields = ('title', 'slug', 'category', 'body', 'image', 'status')


def robots_txt(_request):
    return HttpResponse('User-agent: *\nAllow: /\nSitemap: /sitemap.xml', content_type='text/plain')
