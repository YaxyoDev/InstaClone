from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import User, Post, Like, Dislike
from .forms import RegisterForm, LoginForm, EditProfileForm, PostForm, SearchForm


# ───────────────────────────── AUTH ─────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Xush kelibsiz!")
        return redirect('home')
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Username yoki parol noto'g'ri.")
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ───────────────────────────── HOME ─────────────────────────────

@login_required
def home_view(request):
    posts = Post.objects.select_related('user').prefetch_related('like_set', 'dislike_set').order_by('-created_at')
    liked_posts = Like.objects.filter(user=request.user).values_list('post_id', flat=True)
    disliked_posts = Dislike.objects.filter(user=request.user).values_list('post_id', flat=True)
    return render(request, 'pages/home.html', {
        'posts': posts,
        'liked_posts': list(liked_posts),
        'disliked_posts': list(disliked_posts),
        'active_tab': 'home',
    })


# ───────────────────────────── SEARCH ───────────────────────────

@login_required
def search_view(request):
    query = request.GET.get('q', '').strip()
    results = []
    history = request.session.get('search_history', [])

    if query:
        results = User.objects.filter(
            Q(username__icontains=query) | Q(bio__icontains=query)
        ).exclude(id=request.user.id)[:20]

        if query not in history:
            history.insert(0, query)
            history = history[:10]
            request.session['search_history'] = history

    return render(request, 'pages/search.html', {
        'query': query,
        'results': results,
        'history': history,
        'active_tab': 'search',
    })


def clear_search_history(request):
    if request.method == 'POST':
        request.session['search_history'] = []
    return redirect('search')


# ───────────────────────────── CHAT ─────────────────────────────

@login_required
def chat_view(request):
    return render(request, 'pages/chat.html', {'active_tab': 'chat'})


# ───────────────────────────── PROFILE ──────────────────────────

@login_required
def profile_view(request, username=None):
    if username:
        profile_user = get_object_or_404(User, username=username)
    else:
        profile_user = request.user
    posts = Post.objects.filter(user=profile_user).order_by('-created_at')
    return render(request, 'pages/profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'active_tab': 'profile',
        'is_own_profile': profile_user == request.user,
    })


@login_required
def edit_profile_view(request):
    form = EditProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profil yangilandi!")
        return redirect('profile')
    return render(request, 'pages/edit_profile.html', {'form': form})


# ───────────────────────────── POSTS ────────────────────────────

@login_required
def create_post_view(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.user = request.user
        post.save()
        messages.success(request, "Post muvaffaqiyatli qo'shildi!")
        return redirect('home')
    return render(request, 'pages/create_post.html', {'form': form})


@login_required
def delete_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post o'chirildi.")
        return redirect('profile')
    return render(request, 'pages/delete_post.html', {'post': post})


# ───────────────────────────── LIKE / DISLIKE ───────────────────

@login_required
def like_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    Dislike.objects.filter(post=post, user=request.user).delete()
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required
def dislike_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    Like.objects.filter(post=post, user=request.user).delete()
    dislike, created = Dislike.objects.get_or_create(post=post, user=request.user)
    if not created:
        dislike.delete()
    return redirect(request.META.get('HTTP_REFERER', 'home'))
