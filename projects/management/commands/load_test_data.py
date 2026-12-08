from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from projects.models import Project

User = get_user_model()

PASSWORD = "testpass123"

TEST_DATA = [
    {
        "email": "ivan@example.com",
        "name": "Иван",
        "surname": "Петров",
        "about": "Бэкенд-разработчик, пишу на Python.",
        "favorites": ["Портфолио для дизайнеров"],
        "joins": ["Библиотека иконок"],
        "projects": [
            ("Трекер привычек", "Веб-приложение для отслеживания ежедневных привычек."),
            (
                "Бот для заметок",
                "Telegram-бот, который сохраняет заметки и напоминает о них.",
            ),
        ],
    },
    {
        "email": "anna@example.com",
        "name": "Анна",
        "surname": "Смирнова",
        "about": "Фронтенд-разработчица.",
        "favorites": ["Трекер привычек", "Анализ цен на квартиры"],
        "joins": ["Трекер привычек"],
        "projects": [
            ("Портфолио для дизайнеров", "Конструктор простых сайтов-портфолио."),
        ],
    },
    {
        "email": "oleg@example.com",
        "name": "Олег",
        "surname": "Кузнецов",
        "about": "Дизайнер интерфейсов.",
        "favorites": ["Бот для заметок"],
        "joins": ["Портфолио для дизайнеров"],
        "projects": [
            ("Библиотека иконок", "Открытый набор иконок для веб-проектов."),
        ],
    },
    {
        "email": "maria@example.com",
        "name": "Мария",
        "surname": "Волкова",
        "about": "Изучаю анализ данных.",
        "favorites": [],
        "joins": ["Бот для заметок"],
        "projects": [
            ("Анализ цен на квартиры", "Сбор и визуализация данных о ценах на жильё."),
        ],
    },
]


class Command(BaseCommand):
    help = "Создаёт тестовых пользователей и проекты"

    def handle(self, *args, **options):
        for item in TEST_DATA:
            if User.objects.filter(email=item["email"]).exists():
                continue
            user = User.objects.create_user(
                email=item["email"],
                password=PASSWORD,
                name=item["name"],
                surname=item["surname"],
                about=item["about"],
            )
            for name, description in item["projects"]:
                project = Project.objects.create(
                    name=name, description=description, owner=user
                )
                project.participants.add(user)

        for item in TEST_DATA:
            user = User.objects.get(email=item["email"])
            user.favorites.add(*Project.objects.filter(name__in=item["favorites"]))
            for project in Project.objects.filter(name__in=item["joins"]):
                project.participants.add(user)
        self.stdout.write(self.style.SUCCESS("Тестовые данные загружены"))
