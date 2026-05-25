"""
Management command to seed ProductCategory and ProductImage records with
placeholder images generated on-the-fly (no external files required).

Usage:
    python manage.py seed_products --settings=application.settings.local
    python manage.py seed_products --clear --settings=application.settings.local
"""

import io
import random
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from landing.models import ProductCategory, ProductImage


# --------------------------------------------------------------------------- #
# Seed data
# --------------------------------------------------------------------------- #

CATEGORIES = [
    {
        "title": "Temir-Beton Ustunlar",
        "description": (
            "Qurilish loyihalarida ishlatiladigan yuqori sifatli "
            "temir-beton ustunlar. GOST talablariga to'liq mos keladi."
        ),
        "images": [
            "Ustun 150×150 mm",
            "Ustun 200×200 mm",
            "Ustun 250×300 mm",
            "Ustun 300×400 mm",
        ],
    },
    {
        "title": "Temir-Beton Balka va Rigel",
        "description": (
            "Katta qo'llanma yuklama uchun mo'ljallangan balkalar va "
            "rigellar. Ko'p qavatli binolar uchun ideal."
        ),
        "images": [
            "Balka BP-1",
            "Balka BP-2",
            "Rigel R-1",
            "Rigel R-2",
            "Balka 300×500 mm",
        ],
    },
    {
        "title": "Temir-Beton Plitalar",
        "description": (
            "Pol va tom qoplamasi uchun ishlatiladigan temir-beton "
            "plitalar. Turli o'lchamlarda mavjud."
        ),
        "images": [
            "PK 48-15-8",
            "PK 60-15-8",
            "PK 72-15-8",
            "PB 50-15-8",
        ],
    },
    {
        "title": "Poydevor Bloklari (FBS)",
        "description": (
            "Zamin poydevori qurishda ishlatiladigan FBS bloklari. "
            "Yuqori mustahkamlik va uzoq xizmat muddatiga ega."
        ),
        "images": [
            "FBS 9-3-6",
            "FBS 12-4-6",
            "FBS 24-4-6",
            "FBS 24-5-6",
        ],
    },
    {
        "title": "Temir-Beton Svaya",
        "description": (
            "Zaif zamin sharoitlarida ishlatilishi uchun mo'ljallangan "
            "qoqma svayalar. Har xil qirra shakllarda ishlab chiqariladi."
        ),
        "images": [
            "Svaya C 30-30",
            "Svaya C 35-35",
            "Svaya C 40-40",
        ],
    },
    {
        "title": "Beton Halqalar (KS)",
        "description": (
            "Quduqlar, kollektor va kanalizatsiya tizimlarida "
            "ishlatiladigan temir-beton halqalar."
        ),
        "images": [
            "KS 10-9",
            "KS 15-9",
            "KS 20-9",
            "KS 25-9",
        ],
    },
    {
        "title": "Yo'l Bordyurlari",
        "description": (
            "Yo'l chekkalarini belgilash va ajratish uchun ishlatiladigan "
            "beton bordyurlar. Yuqori chidamlilik va estetik ko'rinish."
        ),
        "images": [
            "BD 100×30×18",
            "BD 100×20×8",
            "BD 60×20×8",
        ],
    },
    {
        "title": "Beton Quvurlar",
        "description": (
            "Drenaj va kanalizatsiya tizimi uchun beton quvurlar. "
            "Turli diametrda, GOST 6482 standartiga mos."
        ),
        "images": [
            "TBB Ø300",
            "TBB Ø400",
            "TBB Ø500",
            "TBB Ø600",
        ],
    },
]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _make_placeholder_png(width: int, height: int, label: str) -> bytes:
    """
    Generate a minimal solid-colour PNG with the given label text.
    Falls back to a tiny 1×1 white PNG if Pillow is not installed.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
        colours = [
            (52, 73, 94),   # dark slate
            (44, 62, 80),   # midnight blue
            (39, 55, 70),   # wet asphalt
            (84, 95, 106),  # grey
            (72, 84, 96),   # blue-grey
        ]
        bg = random.choice(colours)
        img = Image.new("RGB", (width, height), bg)
        draw = ImageDraw.Draw(img)
        # Try to use a basic font; fallback to default if unavailable
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        except Exception:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), label, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(((width - tw) // 2, (height - th) // 2), label, fill=(255, 255, 255), font=font)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except ImportError:
        # 1×1 white PNG (binary literal)
        return (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
            b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00"
            b"\x00\x0cIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xdc"
            b"\xccY\xe7\x00\x00\x00\x00IEND\xaeB`\x82"
        )


# --------------------------------------------------------------------------- #
# Command
# --------------------------------------------------------------------------- #

class Command(BaseCommand):
    help = "Seed the database with concrete product categories and placeholder images."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete all existing ProductCategory and ProductImage records first.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            count, _ = ProductCategory.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"Cleared {count} existing records."))

        for order, data in enumerate(CATEGORIES, start=1):
            category, created = ProductCategory.objects.get_or_create(
                title=data["title"],
                defaults={
                    "description": data["description"],
                    "order": order,
                    "is_active": True,
                },
            )

            if not created:
                self.stdout.write(f"  Skipped (already exists): {category.title}")
                continue

            # Generate and attach a cover image
            cover_bytes = _make_placeholder_png(800, 600, data["title"])
            cover_name = f"cover_{order}.png"
            category.cover_image.save(cover_name, ContentFile(cover_bytes), save=True)

            # Attach gallery images
            for img_order, img_label in enumerate(data["images"], start=1):
                img_bytes = _make_placeholder_png(1024, 768, img_label)
                img_name = f"cat{order}_img{img_order}.png"
                product_image = ProductImage(
                    category=category,
                    alt_text=img_label,
                    order=img_order,
                )
                product_image.image.save(img_name, ContentFile(img_bytes), save=True)

            self.stdout.write(
                self.style.SUCCESS(
                    f"  Created: {category.title} "
                    f"({len(data['images'])} images)"
                )
            )

        self.stdout.write(self.style.SUCCESS("\nDone! Product categories seeded successfully."))
