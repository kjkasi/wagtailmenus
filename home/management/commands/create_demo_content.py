from django.core.management.base import BaseCommand

from wagtail.models import Page, Site
from wagtailmenus.models import FlatMenu, FlatMenuItem, MainMenu, MainMenuItem

from home.models import HomePage


PAGE_TREE = [
    {
        "title": "Home",
        "slug": "demo-home",
        "intro": "Демо-страница для проверки всех меню wagtailmenus.",
        "body": "<p>Используйте боковые блоки и верхнюю навигацию, чтобы увидеть разные типы меню.</p>",
        "show_in_menus": True,
        "children": [
            {
                "title": "About",
                "slug": "about",
                "intro": "Раздел с вложенными страницами для section_menu и sub_menu.",
                "body": "<p>Эта страница показывает раздел сайта с дочерней навигацией.</p>",
                "show_in_menus": True,
                "children": [
                    {
                        "title": "Team",
                        "slug": "team",
                        "intro": "Дочерняя страница раздела About.",
                        "body": "<p>Откройте эту страницу, чтобы увидеть активные состояния меню.</p>",
                        "show_in_menus": True,
                    },
                    {
                        "title": "Careers",
                        "slug": "careers",
                        "intro": "Еще одна дочерняя страница раздела About.",
                        "body": "<p>Она нужна для проверки соседних пунктов section_menu.</p>",
                        "show_in_menus": True,
                    },
                ],
            },
            {
                "title": "Services",
                "slug": "services",
                "intro": "Раздел услуг с вложенными страницами.",
                "body": "<p>Главное меню и flat menu могут раскрывать дочерние страницы этого раздела.</p>",
                "show_in_menus": True,
                "children": [
                    {
                        "title": "Consulting",
                        "slug": "consulting",
                        "intro": "Дочерняя страница раздела Services.",
                        "body": "<p>Страница для демонстрации вложенной навигации.</p>",
                        "show_in_menus": True,
                    },
                    {
                        "title": "Support",
                        "slug": "support",
                        "intro": "Еще одна дочерняя страница раздела Services.",
                        "body": "<p>Страница для проверки children_menu и section_menu.</p>",
                        "show_in_menus": True,
                    },
                ],
            },
            {
                "title": "Contact",
                "slug": "contact",
                "intro": "Контактная страница для главного и сервисных меню.",
                "body": "<p>Этот пункт также добавлен во flat menu.</p>",
                "show_in_menus": True,
            },
        ],
    }
]


class Command(BaseCommand):
    help = "Create demo Wagtail pages and wagtailmenus menu entries."

    def add_arguments(self, parser):
        parser.add_argument(
            "--preserve-menus",
            action="store_true",
            help="Do not delete existing items in demo menus before adding demo items.",
        )

    def handle(self, *args, **options):
        root = Page.get_first_root_node()
        site = Site.objects.get(is_default_site=True)

        pages = {}
        home_page = self.create_page_tree(root, PAGE_TREE[0], pages)

        site.root_page = home_page
        site.hostname = "127.0.0.1"
        site.port = 8000
        site.site_name = "Wagtailmenus example"
        site.save()

        self.create_main_menu(site, pages, preserve=options["preserve_menus"])
        self.create_flat_menus(site, pages, preserve=options["preserve_menus"])

        self.stdout.write(self.style.SUCCESS("Demo pages and menus created."))
        self.stdout.write("Open http://127.0.0.1:8000/ after starting runserver.")

    def create_page_tree(self, parent, data, pages):
        page = self.get_or_create_page(parent, data)
        pages[data.get("key", data["slug"])] = page

        for child_data in data.get("children", []):
            self.create_page_tree(page, child_data, pages)

        return page

    def get_or_create_page(self, parent, data):
        existing = (
            Page.objects.child_of(parent)
            .filter(slug=data["slug"])
            .specific()
            .first()
        )

        if existing:
            if not isinstance(existing, HomePage):
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped existing non-HomePage page: {existing.url_path}"
                    )
                )
                return existing
            page = existing
            page.title = data["title"]
            page.draft_title = data["title"]
            page.intro = data.get("intro", "")
            page.body = data.get("body", "")
            page.show_in_menus = data.get("show_in_menus", True)
            page.save_revision().publish()
            return page

        page = HomePage(
            title=data["title"],
            slug=data["slug"],
            intro=data.get("intro", ""),
            body=data.get("body", ""),
            show_in_menus=data.get("show_in_menus", True),
        )
        parent.add_child(instance=page)
        page.save_revision().publish()
        return page

    def create_main_menu(self, site, pages, preserve=False):
        menu = MainMenu.get_for_site(site)
        menu.max_levels = 3
        menu.save()

        if not preserve:
            menu.menu_items.all().delete()

        self.add_main_item(menu, pages["demo-home"], 0, "Home", allow_subnav=True)
        self.add_main_item(menu, pages["about"], 1, "About", allow_subnav=True)
        self.add_main_item(menu, pages["services"], 2, "Services", allow_subnav=True)
        self.add_main_item(menu, pages["contact"], 3, "Contact")

    def create_flat_menus(self, site, pages, preserve=False):
        footer, _ = FlatMenu.objects.get_or_create(
            site=site,
            handle="footer",
            defaults={
                "title": "Footer",
                "heading": "Footer menu",
                "max_levels": 2,
            },
        )
        footer.title = "Footer"
        footer.heading = "Footer menu"
        footer.max_levels = 2
        footer.save()

        utility, _ = FlatMenu.objects.get_or_create(
            site=site,
            handle="utility",
            defaults={
                "title": "Utility",
                "heading": "Utility menu",
                "max_levels": 1,
            },
        )
        utility.title = "Utility"
        utility.heading = "Utility menu"
        utility.max_levels = 1
        utility.save()

        if not preserve:
            footer.menu_items.all().delete()
            utility.menu_items.all().delete()

        self.add_flat_item(footer, pages["about"], 0, "About", allow_subnav=True)
        self.add_flat_item(footer, pages["services"], 1, "Services", allow_subnav=True)
        self.add_flat_item(footer, pages["contact"], 2, "Contact")
        self.add_flat_url(footer, "https://github.com/jazzband/wagtailmenus", 3, "wagtailmenus on GitHub")

        self.add_flat_item(utility, pages["team"], 0, "Team")
        self.add_flat_item(utility, pages["careers"], 1, "Careers")
        self.add_flat_url(utility, "/admin/", 2, "Wagtail admin")

    def add_main_item(self, menu, page, sort_order, text="", allow_subnav=False):
        MainMenuItem.objects.create(
            menu=menu,
            link_page=page,
            link_text=text,
            sort_order=sort_order,
            allow_subnav=allow_subnav,
        )

    def add_flat_item(self, menu, page, sort_order, text="", allow_subnav=False):
        FlatMenuItem.objects.create(
            menu=menu,
            link_page=page,
            link_text=text,
            sort_order=sort_order,
            allow_subnav=allow_subnav,
        )

    def add_flat_url(self, menu, url, sort_order, text):
        FlatMenuItem.objects.create(
            menu=menu,
            link_url=url,
            link_text=text,
            sort_order=sort_order,
        )
