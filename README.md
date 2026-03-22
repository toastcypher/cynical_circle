Автотесты для Cynical Circle API.

Описание:
Проект содержит автотесты для Cynical Circle API.
Реализован минимальный тестовый фреймворк с разделением на слои:
* API Client слой (транспортный уровень)
* Fixtures / Data слой (генерация и подготовка тестовых данных)
* Asserts слой (логика проверок)

Тесты написаны с использованием pytest.

Структура проекта:
* clients/
  * base_api_client.py
  * cynical_api_client.py
* data/
  * auth_payloads.py
  * user_payloads.py
  * post_payloads.py
  * comment_payloads.py
* asserts/
  * response_asserts.py
  * auth_asserts.py
  * user_asserts.py
  * post_asserts.py
  * comment_asserts.py
  * stat_asserts.py
* tests/
  * conftest.py
  * test_auth.py
  * test_users.py
  * test_posts.py
  * test_comments.py
  * test_stats.py
  * test_root.py
* config.py
* pytest.ini
* requirements.txt

Установка:
1. Создание виртуального окружения:
   * python -m venv venv
   * source venv/bin/activate
2. Установка зависимостей:
   * pip install -r requirements.txt

Переменные окружения:
* При необходимости можно явно задать:
  * export AUTH_EMAIL=your_email
  * export AUTH_PASSWORD=your_password
* Если AUTH_EMAIL и AUTH_PASSWORD не заданы, авторизованные тесты могут использовать автосоздание тестового пользователя через API.

Запуск тестов:
* `python -m pytest` полный запуск
* `python -m pytest -q` только результаты
* `python -m pytest -m auth` авторизация
* `python -m pytest -m users` пользователи
* `python -m pytest -m posts` посты
* `python -m pytest -m comments` комментарии
* `python -m pytest -m stats` статистика
* `python -m pytest -m root` root endpoint

Реализованы проверки для:
* Авторизации:
  * логин
  * logout
  * refresh token
  * получение текущего пользователя
* Пользователей:
  * создание пользователя
  * получение списка пользователей
  * пагинация
  * получение пользователя по id
  * удаление пользователя
  * изменение статуса пользователя
* Постов:
  * создание поста
  * получение списка постов
  * пагинация
  * получение поста по id
  * удаление поста
  * добавление реакции
* Комментариев:
  * создание комментария
  * получение списка комментариев поста
  * пагинация
  * удаление комментария
* Статистики:
  * получение статистики
  * проверка структуры ответа
* Root endpoint:
  * получение информации о сервисе

Особенности проекта:
* Предметные endpoint-методы вынесены в `cynical_api_client.py`.
* `base_api_client.py` отвечает только за транспортный уровень, headers, retries и логирование.
* Для негативных сценариев используются методы вида `*_with_payload(...)`, чтобы можно было отправлять неполные или невалидные body через API.
* Для pagination-тестов сравнение выполняется по стабильным полям (`id`), а не по полному объекту ответа.

Особенности API:
* Базовый URL проекта по умолчанию задан в `config.py`: `http://178.215.236.254`
* Некоторые проверки зависят от фактического поведения сервера, поэтому при изменении API может потребоваться корректировка ожидаемых статусов.
