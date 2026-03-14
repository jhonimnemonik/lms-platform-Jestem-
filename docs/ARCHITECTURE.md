# Анализ и улучшение структуры проекта Jestem

## 1. Текущее состояние

### Сильные стороны
- Разделение `selectors.py` / `services.py` в courses
- Структура `config/` + `apps/`
- Использование `python-dotenv`, PostgreSQL
- Кастомная модель User с ролями

### Пробелы
| Область | Проблема |
|---------|----------|
| **Модели** | Нет оплаты, прогресса, метаданных, мягкого удаления |
| **Безопасность** | Нет rate limiting, ограничений на API |
| **Масштаб** | Один монолит, нет Celery, кэширования |
| **Тесты** | Пустые `tests.py` |
| **API** | Только шаблоны, нет REST/API |
| **Мультитенантность** | Нет поддержки нескольких школ/организаций |

---

## 2. Предлагаемая структура проекта

```
jestem/
├── manage.py
├── requirements/
│   ├── base.txt
│   ├── dev.txt
│   └── prod.txt
│
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   └── celery.py                    # при масштабировании
│
├── apps/
│   ├── accounts/
│   │   ├── models.py
│   │   ├── services.py              # логика регистрации, профиля
│   │   ├── selectors.py
│   │   └── ...
│   │
│   ├── courses/
│   │   ├── models.py
│   │   ├── selectors.py
│   │   ├── services.py
│   │   └── ...
│   │
│   ├── lessons/
│   │   ├── models.py                # Lesson вынести сюда при росте
│   │   ├── selectors.py
│   │   └── services.py
│   │
│   ├── enrollments/                 # новый app
│   │   ├── models.py                # Enrollment, LessonProgress
│   │   ├── services.py
│   │   └── selectors.py
│   │
│   ├── payments/                    # новый app
│   │   ├── models.py
│   │   └── services.py
│   │
│   └── notifications/               # новый app (опционально)
│
├── core/                            # общие компоненты
│   ├── mixins.py                    # SoftDeleteMixin, TimestampMixin
│   ├── managers.py
│   └── exceptions.py
│
├── templates/
├── static/
└── locale/                          # i18n
```

---

## 3. Рекомендуемые изменения по модулям

### 3.1 Модели (courses)

```python
# Добавить для масштабируемости:

class Course(models.Model):
    # Существующие поля +
    slug = models.SlugField(unique=True)           # SEO, human-readable URLs
    thumbnail = models.ImageField(blank=True)      # превью курса
    level = models.CharField(choices=LEVEL_CHOICES) # A1, A2, B1...
    duration_hours = models.PositiveIntegerField(default=0)
    max_students = models.PositiveIntegerField(null=True, blank=True)  # лимит
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True)    # учитель
    updated_at = models.DateTimeField(auto_now=True)

class Lesson(models.Model):
    # Существующие +
    duration_minutes = models.PositiveIntegerField(default=0)
    is_preview = models.BooleanField(default=False)  # бесплатный превью
```

### 3.2 Новый app: enrollments

```python
# apps/enrollments/models.py

class Enrollment(models.Model):
    # перенести из courses
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)  # подписки
    # unique_together сохранить

class LessonProgress(models.Model):
    """Прогресс прохождения урока — ключевая модель для онлайн-школы."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    lesson = models.ForeignKey('courses.Lesson', on_delete=models.CASCADE)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_position_seconds = models.PositiveIntegerField(default=0)  # для видео
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'lesson')
```

### 3.3 Модель User (accounts)

```python
# Расширения:
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    preferred_language = models.CharField(max_length=10, default='ru')
    bio = models.TextField(blank=True)
```

---

## 4. Настройки (settings)

### 4.1 Разделение окружений

```
config/settings/
├── base.py      # общие настройки
├── dev.py       # DEBUG=True, dev инструменты
└── prod.py      # DEBUG=False, security, cache, celery
```

### 4.2 Рекомендуемые настройки для масштабирования

```python
# base.py
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': os.getenv('REDIS_URL', 'redis://127.0.0.1:6379/1'),
    }
}

# Для статики при Nginx
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Логирование
LOGGING = {...}

# i18n
LANGUAGE_CODE = 'ru'
LANGUAGES = [('ru', 'Russian'), ('en', 'English')]
```

---

## 5. API (при переходе на SPA / мобильное приложение)

```
apps/
└── api/
    ├── v1/
    │   ├── courses/
    │   ├── lessons/
    │   ├── enrollments/
    │   └── auth/
    └── serializers/
```

Инструменты: **Django REST Framework** + **djangorestframework-simplejwt**.

---

## 6. Фоновые задачи (Celery)

Для уведомлений, отчётов, экспорта:

```
config/celery.py
apps/notifications/tasks.py   # отправка email при записи на курс
apps/courses/tasks.py         # генерация превью, конвертация видео
```

---

## 7. Безопасность

| Мера | Инструмент |
|------|------------|
| Rate limiting | `django-ratelimit` или Nginx |
| CORS | `django-cors-headers` |
| CSRF | уже есть |
| Хелсчеки | `django-health-check` |
| Секреты | только env, не в коде |

---

## 8. Тестирование

```
apps/
└── courses/
    └── tests/
        ├── test_models.py
        ├── test_views.py
        ├── test_selectors.py
        └── test_services.py
```

- `pytest` + `pytest-django`
- Тесты на `selectors` и `services` (unit)
- Тесты на `views` (integration)

---

## 9. Приоритеты внедрения

### Фаза 1 (быстрые победы)
1. Разделить `settings` на base/dev/prod
2. Добавить `LessonProgress` и логику прогресса
3. Добавить `slug` к `Course` для URL
4. Настроить базовые тесты

### Фаза 2 (рост)
5. App `enrollments` (Enrollment + LessonProgress)
6. App `payments` (заглушка для Stripe/ЮKassa)
7. Redis + кэширование списка курсов

### Фаза 3 (масштаб)
8. REST API (DRF)
9. Celery для фоновых задач
10. Мониторинг (Sentry, Prometheus)

---

## 10. Зависимости (requirements)

```
# base.txt
Django>=5.0
psycopg[binary]>=3.1
python-dotenv
django-environ  # альтернатива dotenv с валидацией

# dev.txt
pytest
pytest-django
factory-boy
django-debug-toolbar
django-extensions

# prod.txt
gunicorn
whitenoise
redis
celery
django-redis
```

---

## Резюме

Текущая архитектура хороша для старта: разделение selectors/services, чёткая структура `config` + `apps`. Для масштабируемой онлайн-школы важны:

1. **Модель прогресса** (LessonProgress) — основа аналитики и UX
2. **Разделение enrollments** — отдельный app для записей и прогресса
3. **Разделение settings** — dev/prod
4. **Кэш** — Redis для тяжёлых выборок
5. **API** — при переходе на SPA/мобильное приложение
6. **Тесты** — на selectors и services

Можно внедрять по фазам, начиная с Фазы 1.
