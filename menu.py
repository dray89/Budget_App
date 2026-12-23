from enum import Enum
from typing import Optional
from PIL import Image, ImageDraw, ImageFont
from OpenGL.GL import (
    glGenTextures,
    glBindTexture,
    glTexImage2D,
    glTexParameteri,
    GL_TEXTURE_2D,
    GL_RGBA,
    GL_UNSIGNED_BYTE,
    GL_LINEAR,
    GL_CLAMP_TO_EDGE,
    GL_TEXTURE_MIN_FILTER,
    GL_TEXTURE_MAG_FILTER,
    GL_TEXTURE_WRAP_S,
    GL_TEXTURE_WRAP_T,
)
from helpers import draw_rect, draw_texture, resource_path
from view_constants import ViewConstants
import webbrowser
import urllib.parse


class MenuConstants(Enum):
    """Menu sidebar configuration constants."""
    # Sidebar dimensions
    WIDTH = ViewConstants.SIDEBAR_WIDTH.value
    HEIGHT = 2000  # Large value for full coverage
    BORDER_WIDTH = 1

    # Button layout
    PADDING_LEFT = 10
    PADDING_TOP = 20
    BUTTON_HEIGHT = 36
    BUTTON_SPACING = 8
    BUTTON_OFFSET_X = 8
    FONT_SIZE = 16
    ACTIVE_INDICATOR_WIDTH = 4

    # Colors
    BG_COLOR = (1, 1, 1, 1)  # White sidebar background
    ACTIVE_BG = (0.98, 0.93, 0.90, 1.0)  # Subtle warm cream/peach highlight (RGBA 0-1)
    ACTIVE_INDICATOR_COLOR = (130 / 255, 50 / 255, 30 / 255, 1.0)  # Reddish-orange accent bar (RGBA 0-1)
    ACTIVE_TEXT = (105, 24, 0, 255)  # Deep reddish-orange text (RGBA 0-255)
    INACTIVE_TEXT = (130, 50, 30, 255)  # Warm reddish-orange / terracotta text (RGBA 0-255)
    BORDER_COLOR = (1, 1, 1, 1)

    SUBJECT = f"{ViewConstants.APP_NAME.value} - Support Request"
    BODY = f"""Hi,

I need help with {ViewConstants.APP_NAME.value}.

[Please describe your issue here]

---
Sent from {ViewConstants.APP_NAME.value}
"""


class MenuItems(Enum):
    """Sidebar menu items mapping view names to display text."""
    WELCOME = "Welcome"
    EXPENSES = "Expenses"
    INCOME = "Income"
    TRANSFERS = "Transfers"
    DASHBOARD = "Dashboard"
    ADD_PLANNED_TRANSACTION = "Add Planned"
    PLAID = "Plaid"
    UPLOAD = "Upload"
    CONTACT = "Contact"


class Sidebar:
    """Navigation sidebar with reddish-orange text buttons and active highlight.

    The sidebar draws a vertical list of view names. Clicking an item
    sets it active and asks the :class:`ViewManager` to switch.
    """

    def __init__(self):
        """Initialize sidebar with default items and initial selection."""
        self.view_mgr = None  # Assigned after construction
        self.active = MenuItems.WELCOME.name  # Default active item
        self.font = ImageFont.truetype(
            resource_path(ViewConstants.FONT_TYPE.value),
            MenuConstants.FONT_SIZE.value,
        )
        # Pre-render and cache text textures for active and inactive states
        self.text_textures = self._create_text_textures()

    def _render_text_texture(self, text: str, color: tuple) -> tuple:
        """Render text string to a cached OpenGL RGBA texture."""
        tmp = Image.new("RGBA", (1, 1))
        d = ImageDraw.Draw(tmp)
        bbox = d.textbbox((0, 0), text, font=self.font)
        text_w = max(1, bbox[2] - bbox[0])
        text_h = max(1, bbox[3] - bbox[1])

        img = Image.new("RGBA", (text_w, text_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.text((-bbox[0], -bbox[1]), text, font=self.font, fill=color)
        img_data = img.tobytes("raw", "RGBA", 0, -1)

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(
            GL_TEXTURE_2D,
            0,
            GL_RGBA,
            text_w,
            text_h,
            0,
            GL_RGBA,
            GL_UNSIGNED_BYTE,
            img_data,
        )
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

        return (tex_id, text_w, text_h)

    def _create_text_textures(self) -> dict:
        """Pre-render active and inactive OpenGL textures for all menu items."""
        textures = {}
        for item in MenuItems:
            textures[item.name] = {
                "active": self._render_text_texture(item.value, MenuConstants.ACTIVE_TEXT.value),
                "inactive": self._render_text_texture(item.value, MenuConstants.INACTIVE_TEXT.value),
            }
        return textures

    def draw(self):
        """Render the sidebar background, border, and text navigation buttons."""
        # Draw the sidebar background rectangle
        draw_rect(0, 0, MenuConstants.WIDTH.value, MenuConstants.HEIGHT.value, MenuConstants.BG_COLOR.value)

        # Draw the thin line on the right edge of the sidebar
        draw_rect(
            MenuConstants.WIDTH.value - MenuConstants.BORDER_WIDTH.value,
            0,
            MenuConstants.BORDER_WIDTH.value,
            MenuConstants.HEIGHT.value,
            MenuConstants.BORDER_COLOR.value,
        )

        # Start at the top where the first button should go
        y = MenuConstants.PADDING_TOP.value
        btn_h = MenuConstants.BUTTON_HEIGHT.value
        btn_w = MenuConstants.WIDTH.value - MenuConstants.BORDER_WIDTH.value

        # Draw each text button
        for item in MenuItems:
            is_active = (item.name == self.active)

            if is_active:
                draw_rect(0, y, btn_w, btn_h, MenuConstants.ACTIVE_BG.value)
                draw_rect(
                    0,
                    y,
                    MenuConstants.ACTIVE_INDICATOR_WIDTH.value,
                    btn_h,
                    MenuConstants.ACTIVE_INDICATOR_COLOR.value,
                )

            state = "active" if is_active else "inactive"
            tex_id, text_w, text_h = self.text_textures[item.name][state]

            text_x = MenuConstants.PADDING_LEFT.value + MenuConstants.BUTTON_OFFSET_X.value
            text_y = y + (btn_h - text_h) / 2
            draw_texture(tex_id, text_x, text_y, text_w, text_h)

            y += btn_h + MenuConstants.BUTTON_SPACING.value

    def handle_click(self, x: float, y: float) -> bool:
        """Handle click and update the active item if a button is hit.

        Args:
            x (float): Mouse X position.
            y (float): Mouse Y position.

        Returns:
            bool: True if a sidebar button was activated.
        """
        if x > MenuConstants.WIDTH.value:
            return False

        btn_y = MenuConstants.PADDING_TOP.value
        btn_h = MenuConstants.BUTTON_HEIGHT.value

        for item in MenuItems:
            if (0 <= x <= MenuConstants.WIDTH.value and
                    btn_y <= y <= btn_y + btn_h):

                # Handle Contact Support as an action (open email)
                if "CONTACT".lower() in item.name.lower():
                    self._open_support_email()
                    return True

                # Otherwise, switch to the view
                self.active = item.name
                if self.view_mgr:
                    self.view_mgr.switch_to(item.name)

                return True

            btn_y += btn_h + MenuConstants.BUTTON_SPACING.value

        return False

    def _open_support_email(self):
        """Open user's default email client with support email pre-filled."""
        subject = MenuConstants.SUBJECT.value
        body = MenuConstants.BODY.value
        mailto_url = f"mailto:raydebra89@gmail.com?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
        webbrowser.open(mailto_url)
