import os

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create placeholder image files in static/img if they do not exist."

    PLACEHOLDER_FILES = [
        "placeholder.jpg",
        "taipei-night.jpg",
        "host1.jpg",
        "host2.jpg",
        "host3.jpg",
    ]

    def handle(self, *args, **options):
        img_dir = os.path.join(settings.BASE_DIR, "static", "img")
        os.makedirs(img_dir, exist_ok=True)

        created = 0
        for name in self.PLACEHOLDER_FILES:
            path = os.path.join(img_dir, name)
            if not os.path.exists(path):
                with open(path, "w", encoding="utf-8") as f:
                    f.write("placeholder")
                created += 1

        self.stdout.write(
            self.style.SUCCESS(f"Placeholder images ensured ({created} created).")
        )
