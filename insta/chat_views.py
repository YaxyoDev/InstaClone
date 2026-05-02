from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()


@login_required
def chat_list_view(request):
    """Barcha conversationlar ro'yxati"""
    conversations = request.user.conversations.prefetch_related(
        'participants', 'messages'
    ).order_by('-created_at')

    conv_data = []
    for conv in conversations:
        other = conv.get_other_user(request.user)
        last_msg = conv.last_message()
        unread = conv.messages.filter(is_read=False).exclude(sender=request.user).count()
        conv_data.append({
            'conv': conv,
            'other_user': other,
            'last_message': last_msg,
            'unread_count': unread,
        })

    return render(request, 'pages/chat_list.html', {
        'conv_data': conv_data,
        'active_tab': 'chat',
    })


@login_required
def chat_room_view(request, conversation_id):
    """Bitta conversation xonasi"""
    conversation = get_object_or_404(
        Conversation, id=conversation_id
    )

    # Faqat ishtirokchilar kira oladi
    if not conversation.participants.filter(id=request.user.id).exists():
        return redirect('chat_list')

    other_user = conversation.get_other_user(request.user)
    messages = conversation.messages.select_related('sender').order_by('timestamp')

    # O'qilmagan xabarlarni o'qilgan deb belgilash
    conversation.messages.filter(
        is_read=False
    ).exclude(sender=request.user).update(is_read=True)

    return render(request, 'pages/chat_room.html', {
        'conversation': conversation,
        'other_user': other_user,
        'messages': messages,
        'active_tab': 'chat',
    })


@login_required
def start_conversation_view(request, username):
    """Yangi conversation boshlash yoki mavjudini ochish"""
    other_user = get_object_or_404(User, username=username)

    if other_user == request.user:
        return redirect('chat_list')

    # Mavjud conversation bor-yo'qligini tekshirish
    existing = Conversation.objects.filter(
        participants=request.user
    ).filter(
        participants=other_user
    ).first()

    if existing:
        return redirect('chat_room', conversation_id=existing.id)

    # Yangi conversation yaratish
    conversation = Conversation.objects.create()
    conversation.participants.add(request.user, other_user)
    return redirect('chat_room', conversation_id=conversation.id)
