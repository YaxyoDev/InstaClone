from django.urls import path

from . import chat_views
from . import views

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────
    path('register/', views.register_view, name='register'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),

    # ── Main tabs ─────────────────────────────────────────────
    path('',        views.home_view,   name='home'),
    path('search/', views.search_view, name='search'),
    path('search/clear/', views.clear_search_history, name='clear_search_history'),

    # ── Chat ──────────────────────────────────────────────────
    path('chat/',                          chat_views.chat_list_view,          name='chat'),
    path('chat/<uuid:conversation_id>/',   chat_views.chat_room_view,          name='chat_room'),
    path('chat/start/<str:username>/',     chat_views.start_conversation_view, name='start_conversation'),

    # ── Profile (specific paths BEFORE dynamic <username>) ────
    path('profile/edit/',           views.edit_profile_view, name='edit_profile'),
    path('profile/',                views.profile_view,      name='profile'),
    path('profile/<str:username>/', views.profile_view,      name='user_profile'),

    # ── Posts ─────────────────────────────────────────────────
    path('post/create/',                 views.create_post_view,   name='create_post'),
    path('post/<uuid:post_id>/delete/',  views.delete_post_view,   name='delete_post'),
    path('post/<uuid:post_id>/like/',    views.like_post_view,     name='like_post'),
    path('post/<uuid:post_id>/dislike/', views.dislike_post_view,  name='dislike_post'),
]
