# Chat — Django Channels Setup

## 1. O'rnatish

```bash
pip install channels
```

## 2. settings.py ga qo'shish

```python
INSTALLED_APPS = [
    ...
    'channels',
    'insta',
]

# Channels
ASGI_APPLICATION = 'src.asgi.application'

# In-memory channel layer (development uchun)
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    }
}
```

## 3. src/asgi.py — to'liq almashtiring

```python
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from insta.routing import websocket_urlpatterns

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings')

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})
```

## 4. insta/models.py ga qo'shish (Conversation + Message)

`chat_models.py` ichidagi Conversation va Message classlarini
`models.py` ga qo'shing.

## 5. insta/ papkasiga qo'shilishi kerak bo'lgan fayllar

- `consumers.py`   ← WebSocket handler
- `routing.py`     ← WebSocket URL patterns
- `chat_views.py`  ← chat view funksiyalar

## 6. urls.py yangilanish

Yangi `urls.py` dagi chat URL larini qo'shing:
```python
from . import views, chat_views
# chat URLlar avvalgi urls.py ga qo'shilgan
```

## 7. base.html ga chat.css qo'shish

```html
<link rel="stylesheet" href="{% static 'css/chat.css' %}">
```

## 8. search.html ga "Chat boshlash" tugmasi qo'shish

Har bir user result itemga:
```html
<a href="{% url 'start_conversation' u.username %}" class="btn btn-primary btn-sm">
  Chat
</a>
```

## 9. Migrate qilish

```bash
python manage.py makemigrations
python manage.py migrate
```

## 10. Serverni ishga tushirish

```bash
python manage.py runserver
```

> ⚠️ Oddiy `runserver` Channels bilan ishlaydi (development).
> Production uchun `daphne` yoki `uvicorn` ishlatiladi.

## Fayl strukturasi (yangi fayllar)

```
insta/
├── consumers.py        ← yangi
├── routing.py          ← yangi
├── chat_views.py       ← yangi
├── models.py           ← Conversation + Message qo'shiladi
└── urls.py             ← yangilandi

templates/pages/
├── chat_list.html      ← yangi
└── chat_room.html      ← yangi

static/
├── css/chat.css        ← yangi
└── js/chat.js          ← yangi
```
