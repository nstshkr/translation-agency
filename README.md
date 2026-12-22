# Бюро переводов — информационная система

Веб-приложение для автоматизации работы бюро переводов на **Flask + PostgreSQL**: учёт заказов, клиентов и переводчиков, автоматический расчёт стоимости и сроков, разграничение прав доступа и финансовая аналитика.

Учебный проект по курсу «Базы данных» (НИУ МЭИ, вариант 21).

## Демонстрация

- Скриншоты работы: `docs/screenshots/`
<img width="1919" height="931" alt="image" src="https://github.com/user-attachments/assets/24b91e38-7f51-4118-8f85-e9658225bd67" />
<img width="1920" height="930" alt="image" src="https://github.com/user-attachments/assets/98367e5e-24f5-48ae-8869-13f534664d98" />
<img width="1905" height="928" alt="image" src="https://github.com/user-attachments/assets/66f2dee9-fd0b-4f57-91e2-58624239d1b3" />
<img width="1919" height="929" alt="image" src="https://github.com/user-attachments/assets/d1170f7d-0beb-4bda-bd4e-9c39196d24b3" />
<img width="1903" height="930" alt="image" src="https://github.com/user-attachments/assets/d169ac9f-e333-46b3-a613-2313e7c4f641" />
<img width="1919" height="926" alt="image" src="https://github.com/user-attachments/assets/bc85ae2d-ca80-42ad-b178-62cab8cd2621" />
<img width="1919" height="929" alt="image" src="https://github.com/user-attachments/assets/4838609f-9f2c-4425-9861-45eff431489d" />
<img width="1920" height="932" alt="image" src="https://github.com/user-attachments/assets/88adb854-f0ab-4068-87b8-71c07b903c16" />
<img width="1918" height="929" alt="image" src="https://github.com/user-attachments/assets/86bc29dd-b504-4899-9762-827aefbc2f3c" />


## Стек технологий

- **Backend**: Python 3, Flask
- **БД**: PostgreSQL, `psycopg2`
- **Аутентификация**: сессии Flask, хеширование паролей (`Werkzeug`)
- **Frontend**: Jinja2, HTML, CSS

## Функционал

### Роли пользователей

**Гость**
- Регистрация нового клиента (создаётся запись в таблицах `clients` и `users`).
- Вход в систему.

**Клиент (`client`)**
- Просмотр **только своих** заказов (фильтрация на уровне SQL-запроса по `client_id`).
- Личный кабинет со статистикой: количество заказов, общая сумма, дата первого заказа.
- Редактирование профиля (ФИО, компания, email, телефон).
- Нет доступа к созданию/редактированию заказов, базе переводчиков и общей статистике.

**Администратор (`admin`)**
- Создание, редактирование и удаление заказов.
- Ручной или автоматический подбор переводчика по языковой паре.
- Управление переводчиками: добавление, изменение ставки за страницу, привязка и удаление языков.
- Управление справочником языков.
- Просмотр общей статистики по всем заказам (по статусам, выручке за период, распределению по языкам).
- Просмотр детальной статистики и заработка по каждому переводчику.
- Автоматическое обновление просроченных заказов в статус «Задерживается».

### Автоматизация на уровне БД (PostgreSQL)

- **7 таблиц**: `clients`, `users`, `translators`, `languages`, `translator_languages`, `order_statuses`, `orders` (с ограничениями `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `CHECK`, `NOT NULL` и индексами).
- **Функции**:
  - `calculate_deadline_caa_a_17_24` — расчёт дедлайна с учётом объёма, срочности и пропуска выходных дней.
  - `get_translator_orders_caa_a_17_24` — список заказов переводчика.
- **Процедуры**: `add_order_proc`, `update_order_proc`, `delete_order_proc`.
- **Представление**: `full_orders_view_caa_a_17_24` — объединённая выборка заказов с именами клиентов, языками, статусами и переводчиками.
- **Триггеры**:
  - Автоматический расчёт стоимости (`ставка × объём × 1.5` для срочных заказов).
  - Защита системных статусов и главного администратора от изменения/удаления.
  - Нормализация email и названий языков.
  - Проверка на отрицательную ставку и дублирование языков у переводчика.

## Структура проекта

```text
├── app.py                  # Основное Flask-приложение
├── schema.sql              # Схема БД + функции, процедуры, триггеры, тестовые данные
├── backup.sql              # Резервная копия БД (pg_dump)
├── requirements.txt        # Зависимости Python
├── static/
│   └── style.css           # Стили интерфейса
├── templates/              # HTML-шаблоны Jinja2
└── docs/                   # Скриншоты, видео, ER-диаграмма
```
## Запуск локально

## Требования
*Python 3.9+
*PostgreSQL 14+

## Шаги
1. Клонировать репозиторий и создать окружение:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
2. Создать базу данных и применить схему:

```powershell
psql -U postgres -h localhost -p 5433 -c "CREATE DATABASE translating_site_caa_a_17_24 WITH ENCODING 'UTF8';"
psql -U postgres -h localhost -p 5433 -d translating_site_caa_a_17_24 -f schema.sql
```
(Либо восстановить из `backup.sql` через `pg_restore`.)

3. Проверить параметры подключения в app.py:
В функции `get_db_connection()` указаны:

```python
dbname="translating_site_caa_a_17_24",
user="postgres",
password="Qwerty12345",
host="localhost",
port="5433"
```
При необходимости поменяйте пароль и порт под свою локальную установку PostgreSQL.

4. Запустить приложение:

```powershell
python app.py
```
Приложение будет доступно по адресу: ```http://localhost:5001```

Вход по умолчанию
* Логин: admin
* Пароль: admin123

(При первом входе администратор автоматически создаётся/обновляется в БД.)

Автор: Анастасия (nstshkr)
