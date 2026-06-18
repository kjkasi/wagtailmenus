# Wagtailmenus example

Минимальный пример Wagtail-проекта, который показывает все основные меню из `wagtailmenus`:

- `main_menu` - основная навигация сайта.
- `flat_menu` - произвольные меню по handle, например `footer` и `utility`.
- `section_menu` - меню текущего раздела.
- `children_menu` - дочерние страницы текущей страницы.
- `sub_menu` - вложенные уровни для `main_menu`, `flat_menu`, `section_menu` и `children_menu`.

## Запуск

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py create_demo_content
python manage.py runserver
```

После запуска:

- сайт: <http://127.0.0.1:8000/>
- админка Wagtail: <http://127.0.0.1:8000/admin/>

Команда `create_demo_content` создает дерево страниц, назначает страницу `Home` корневой для сайта и заполняет меню `main_menu`, `footer` и `utility`. Повторный запуск обновит демо-страницы и пересоберет демо-меню.

Если нужно сохранить уже добавленные вручную пункты меню, запустите:

```powershell
python manage.py create_demo_content --preserve-menus
```

## Создание стартовой страницы

1. Откройте админку Wagtail.
2. Перейдите в `Pages`.
3. Под корневой страницей создайте страницу типа `Home page`.
4. Опубликуйте страницу.
5. В настройках сайта Wagtail назначьте ее корневой страницей сайта, если она не выбрана автоматически.

Для демонстрации `section_menu`, `children_menu` и `sub_menu` создайте несколько вложенных страниц:

```text
Home
├── About
│   ├── Team
│   └── Careers
└── Services
    ├── Consulting
    └── Support
```

Убедитесь, что страницы опубликованы и отмечены как показываемые в меню, если вы хотите видеть их в автоматических меню.

## Управление меню

### Main menu

Главное меню редактируется в админке Wagtail через раздел `Settings -> Main menu`.

Добавьте пункты меню:

1. Откройте `Settings -> Main menu`.
2. Выберите текущий сайт.
3. Добавьте пункты через `Menu items`.
4. Для каждого пункта выберите страницу Wagtail, внешний URL или собственный текст ссылки.
5. Сохраните изменения.

В шаблоне главное меню выводится так:

```django
{% load menu_tags %}
{% main_menu template="menus/main_menu.html" %}
```

### Flat menus

Flat menu подходит для независимых меню: подвал, сервисные ссылки, ссылки в сайдбаре.

В этом примере используются два handle:

- `footer`
- `utility`

Создайте их в админке:

1. Откройте `Settings -> Flat menus`.
2. Создайте новое меню.
3. Укажите `handle`: `footer` или `utility`.
4. Добавьте пункты меню.
5. Сохраните изменения.

В шаблоне flat menu выводится по handle:

```django
{% load menu_tags %}
{% flat_menu "footer" template="menus/flat_menu.html" %}
{% flat_menu "utility" template="menus/flat_menu.html" %}
```

### Section menu

`section_menu` строится относительно текущей страницы и показывает навигацию текущего раздела. Оно полезно для бокового меню внутри разделов вроде `About` или `Services`.

```django
{% load menu_tags %}
{% section_menu template="menus/section_menu.html" %}
```

Чтобы увидеть результат, откройте вложенную страницу, например `/about/team/`, после создания структуры страниц.

### Children menu

`children_menu` показывает дочерние страницы текущей страницы.

```django
{% load menu_tags %}
{% children_menu template="menus/children_menu.html" %}
```

Чтобы увидеть результат, откройте страницу, у которой есть опубликованные дочерние страницы.

### Sub menu

`sub_menu` используется внутри шаблонов меню для вывода вложенных уровней. В примере он подключен в `templates/menus/menu_items.html` и `templates/menus/sub_menu.html`.

```django
{% load menu_tags %}
{% sub_menu item template="menus/sub_menu.html" %}
```

Чтобы увидеть вложенные уровни, создайте дочерние страницы и добавьте родительский пункт в `main_menu` или `flat_menu`.

## Где находятся шаблоны меню

Все шаблоны лежат в `templates/menus/`:

- `main_menu.html`
- `flat_menu.html`
- `section_menu.html`
- `children_menu.html`
- `menu_items.html`
- `sub_menu.html`

Общий шаблон страницы `templates/base.html` выводит все меню сразу, чтобы поведение было видно на одной странице.
