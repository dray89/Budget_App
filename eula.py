from enum import Enum
from helpers import draw_rect, draw_texture, get_offsets, resource_path, calculate_text_width
from view_constants import ViewConstants
import gl_wrapper as gl


class EulaConstants(Enum):
    """EULA screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60  # Offset from card left edge
    CONTENT_WIDTH = 600  # Max width for text content

    # Title
    TITLE_Y = 110
    TITLE_SIZE = 24
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1

    # Content
    CONTENT_START_Y = 160
    SECTION_SPACING = 25  # Space between sections
    LINE_HEIGHT = 18  # Space between lines within a section
    TEXT_SIZE = 11
    HEADING_SIZE = 12
    HEADING_LETTER_SPACING = 0
    CONTENT_LETTER_SPACING = 0

    # Back button
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 20
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "WELCOME"

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)  # Dark slate
    TEXT_HEADING = (21, 101, 192, 255)  # Blue accent
    TEXT_BODY = (60, 60, 60, 255)  # Dark grey for body text
    BUTTON_BG = (235/255, 220/255, 200/255, 1)

    # Text image assets
    EULA_CONTENT_IMAGE = "Assets/EULA_VIEW.png"
    EULA_IMG_SCALE = 1.3


class Eula:
    """EULA screen showing the End User License Agreement."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the EULA screen.

        Parameters
        ----------
        background : Background
            The shared Background instance for text cutout effects.
        """
        self.background = background
        self.get_offsets = get_offsets

        # Back button
        self.back_btn_texture = gl.load_texture(resource_path(EulaConstants.BACK_BTN_ICON.value), transpose=True)
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + EulaConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = EulaConstants.BACK_BTN_Y_OFFSET.value

        # Load EULA content image
        self.eula_content = gl.load_texture(resource_path(EulaConstants.EULA_CONTENT_IMAGE.value), transpose=True)

    def get_data(self):
        return None

    def draw_eula_content(self):
        """Draw the EULA content image."""
        x = ViewConstants.CARD_X.value + EulaConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + EulaConstants.TITLE_Y.value

        draw_texture(
            self.eula_content[0],
            x,
            y,
            self.eula_content[1].width / EulaConstants.EULA_IMG_SCALE.value,
            self.eula_content[1].height / EulaConstants.EULA_IMG_SCALE.value
        )

    def draw_back_button(self):
        """Draw the back button."""
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            EulaConstants.BACK_BTN_WIDTH.value,
            EulaConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the EULA screen."""
        self.draw_back_button()
        self.draw_eula_content()

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Parameters
        ----------
        x : float
            Mouse X position.
        y : float
            Mouse Y position.

        Returns
        -------
        str
            View name to switch to, or None.
        """
        # Check back button click
        if (self.back_btn_x <= x <= self.back_btn_x + EulaConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + EulaConstants.BACK_BTN_HEIGHT.value):
            return EulaConstants.BACK_BTN_DEST.value
        return None

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        pass

    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        pass

