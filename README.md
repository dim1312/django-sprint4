# Блогикум

Социальная сеть для публикации личных дневников на Django.

## Возможности

- регистрация, вход, смена и восстановление пароля;
- профиль пользователя и его редактирование;
- публикации с изображениями, отложенные публикации;
- комментарии; редактирование и удаление своих постов и комментариев;
- пагинация по 10 публикаций;
- кастомные страницы ошибок 403 (CSRF), 404 и 500.

## Стек

Python 3.12, Django 5.1.1, SQLite, Bootstrap 5.

## Запуск

```bash
python3.12 -m venv venv            # Windows: py -3.12 -m venv venv
source venv/bin/activate           # Windows (Git Bash): source venv/Scripts/activate
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py loaddata db.json   # по желанию: тестовые данные
python blogicum/manage.py createsuperuser    # по желанию: доступ в админку
python blogicum/manage.py runserver
```

Сайт: http://127.0.0.1:8000/, админ-зона: http://127.0.0.1:8000/admin/.

Отправленные письма сохраняются в `blogicum/sent_emails/`.

## Тесты

```bash
python -m pytest
```
