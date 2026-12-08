import random
import uuid
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

AVATAR_SIZE = 200
AVATAR_FONT_SIZE = 100
AVATAR_CENTER = (AVATAR_SIZE // 2, AVATAR_SIZE // 2)
AVATAR_TEXT_COLOR = "white"
AVATAR_TEXT_ANCHOR = "mm"

MUTED_BLUE = "#7a9cc6"
MUTED_GREEN = "#8bb38a"
MUTED_SAND = "#c9a26b"
MUTED_PURPLE = "#a58bc2"
MUTED_PINK = "#c98b8b"
MUTED_TEAL = "#6fa8a3"
AVATAR_COLORS = [
    MUTED_BLUE,
    MUTED_GREEN,
    MUTED_SAND,
    MUTED_PURPLE,
    MUTED_PINK,
    MUTED_TEAL,
]
AVATAR_FONT = (
    settings.BASE_DIR / "static/fonts/Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
)


def generate_avatar(name):
    image = Image.new("RGB", (AVATAR_SIZE, AVATAR_SIZE), random.choice(AVATAR_COLORS))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(AVATAR_FONT), AVATAR_FONT_SIZE)
    draw.text(
        AVATAR_CENTER,
        name[:1].upper(),
        fill=AVATAR_TEXT_COLOR,
        font=font,
        anchor=AVATAR_TEXT_ANCHOR,
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"{uuid.uuid4().hex}.png")
