from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordResetConfirmView
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User


class SafePasswordResetConfirmView(PasswordResetConfirmView):
    """По недействительной ссылке предлагает запросить новую.

    Django в этом случае не передаёт в шаблон форму,
    и без перенаправления страница падает с ошибкой 500.
    """

    def render_to_response(self, context, **response_kwargs):
        if not context['validlink']:
            return redirect('password_reset')
        return super().render_to_response(context, **response_kwargs)


def filter_published(posts):
    return posts.filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )


def select_posts(posts):
    return posts.select_related('author', 'category', 'location')


def fill_missing_category(post):
    """Подставляет заглушку, если категорию поста удалили.

    Шаблоны строят ссылку на категорию и без slug не отрисуются.
    Заглушка существует только в памяти и в базу не сохраняется.
    """
    if post.category is None:
        post.category = Category(
            title='Без категории', slug='no-category', is_published=False
        )
    return post


def get_page(request, posts):
    posts = select_posts(posts).annotate(
        comment_count=Count('comments')
    ).order_by(*Post._meta.ordering)
    page = Paginator(posts, POSTS_BY_PAGE).get_page(request.GET.get('page'))
    page.object_list = [
        fill_missing_category(post) for post in page.object_list
    ]
    return page


def get_visible_post(user, post_id):
    """Автор видит любой свой пост, остальные — только опубликованные."""
    post = get_object_or_404(select_posts(Post.objects), pk=post_id)
    if post.author != user:
        get_object_or_404(filter_published(Post.objects), pk=post_id)
    return post


def index(request):
    return render(request, 'blog/index.html', {
        'page_obj': get_page(request, filter_published(Post.objects))
    })


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': get_page(request, filter_published(category.posts)),
    })


def profile(request, username):
    author = get_object_or_404(User, username=username)
    posts = author.posts.all()
    if request.user != author:
        posts = filter_published(posts)
    return render(request, 'blog/profile.html', {
        'profile': author,
        'page_obj': get_page(request, posts),
    })


@login_required
def edit_profile(request):
    # Отдельный объект: невалидная форма не должна менять request.user,
    # иначе шапка сайта построит ссылку на несуществующее имя.
    user = User.objects.get(pk=request.user.pk)
    form = ProfileForm(request.POST or None, instance=user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', user.username)
    return render(request, 'blog/user.html', {'form': form})


def post_detail(request, post_id):
    post = fill_missing_category(get_visible_post(request.user, post_id))
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    })


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {'form': form})


def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = PostForm(
        request.POST or None, request.FILES or None, instance=post
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/create.html', {'form': form})


def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post)
    })


@login_required
def add_comment(request, post_id):
    post = get_visible_post(request.user, post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    return redirect('blog:post_detail', post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/comment.html', {
        'form': form, 'comment': comment
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
