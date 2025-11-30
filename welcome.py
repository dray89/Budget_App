from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_texture, calculate_text_width, resource_path
from helpers import get_offsets
from view_constants import ViewConstants
import math
import time
import gl_wrapper as gl
from icon import IconConstants
from pathlib import Path

class WelcomeConstants(Enum):
    """Welcome screen configuration constants with modern premium design."""

    # Text colors
    TEXT_TITLE = (45, 55, 72, 255)  # Dark slate for title #2d3748
    TEXT_SUBTITLE = (113, 128, 150, 255)  # Gray for subtitle #718096
    TEXT_BODY = (74, 85, 104, 255)  # Medium gray for body #4a5568
    TEXT_ACCENT = (21, 101, 192, 255)  # Blue accent color
    TEXT_LINK = (21, 101, 192, 255)  # Blue link color
    
    # Feature card colors
    FEATURE_CARD_BG = (1, 1, 1, 1) 
    FEATURE_CARD_BORDER = (1, 1, 1, 1) 
    FEATURE_CARD_HOVER_BORDER = (21/255, 101/255, 192/255, 1)  # Blue border on hover
    FEATURE_TITLE_IMG_SCALE = 1.2

    # Hero section
    HERO_ICON_SIZE = 120  # Icon size
    HERO_ICON_Y_OFFSET = 40  # From top of card (moved up from 60)
    PALM_TREE_SIZE = 200  # Palm tree background size (larger than icon for natural leaf peek)
    PALM_TREE_OFFSET_X = -40  # Horizontal offset from icon center
    PALM_TREE_OFFSET_Y = -40  # Vertical offset from icon center
    TITLE_Y_OFFSET = 220  # Title position from card top
    SUBTITLE_Y_OFFSET = 270  # Subtitle position from card top

    # Feature cards grid
    FEATURES_START_Y = 340  # Where feature grid starts
    FEATURE_CARD_WIDTH = 180
    FEATURE_CARD_HEIGHT = 100
    FEATURE_CARD_GAP = 20
    FEATURE_CARD_RADIUS = 12
    FEATURE_TEXT_Y_OFFSET = 25  # Vertical distance between feature icon and feature text

    # Spacing
    LINE_HEIGHT = 20  # Space between lines
    LETTER_SPACING = 1  # Extra space between letters for title and feature cards
    SUBTITLE_LETTER_SPACING = 1  # Letter spacing for subtitle text
    THICKNESS = 1  # Text thickness for cutout effect

    # Content
    SUBTITLE_SCALE = 1.3
    EULA_Y_OFFSET = 600  # Position near bottom of card
    EULA_IMG_SCALE = 2  # Smaller text size

    FEATURE_ICON_SCALE = 14
    # Feature cards data (emoji, title, description)

    # Text image assets
    TITLE_IMAGE = "Assets/app_name.png"
    SUBTITLE_IMAGE = "Assets/welcome_subtitle.png"
    EULA_PART1_IMAGE = "Assets/EULA_WELCOME_TEXT.png"
    EULA_PART2_IMAGE = "Assets/EULA_LINK_WELCOME.png"

class FeatureTextConstants(Enum):
    FEATURE_PHOTOS_IMAGE = "Assets/photos_welcome_feature_card_text.png"
    FEATURE_PDF_IMAGE = "Assets/pdf_files_feature_card_text.png"
    FEATURE_WORD_IMAGE = "Assets/word_processing_welcome_feature_card_text.png"
    FEATURE_SPREADSHEETS_IMAGE = "Assets/spreadsheets_welcome_feature_card_text.png"
    FEATURE_AUDIO_IMAGE = "Assets/audio_files_welcome_text.png"
    FEATURE_VIDEOS_IMAGE = "Assets/videos_welcome_feature_card_text.png"

class FeatureImageConstants(Enum):
    FEATURE_PHOTOS_IMAGE = 'Assets/folder_images.png'
    FEATURE_WORD_IMAGE = 'Assets/folder_documents_2.png'
    FEATURE_AUDIO_IMAGE = 'Assets/folder_audio_2.png'
    FEATURE_VIDEOS_IMAGE = 'Assets/folder_video.png'
    FEATURE_SPREADSHEETS_IMAGE = 'Assets/folder_spreadsheet.png'
    FEATURE_PDF_IMAGE = 'Assets/pdf_icon.png'

class GettingStarted:
    """The first page people see when they open the app."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Set up the welcome screen with modern premium design.

        Args:
            title: The main title (defaults to WelcomeConstants.WELCOME_TITLE)
            subtitle: The subtitle text (defaults to WelcomeConstants.WELCOME_SUBTITLE)
            background: The shared Background instance for text cutout effects
        """
        # Create our word-drawing helper
        self.text_renderer = TextRenderer()
        self.scroll_offset = 0  # No scrolling on welcome screen
        # Store background reference for text cutouts
        self.background = background

        # Track animation time for floating effect
        self.start_time = time.time()

        self.icon_textures = {}
        self.text_textures = {}
        self.load_resources()

    def load_resources(self):
        self.hero_icon = gl.load_texture(resource_path(IconConstants.ICON_PATH.value), transpose = True)
        self.palm_tree_texture = gl.load_texture(resource_path('Assets/bohemian_palm_2.png'), transpose = True)

        self.title = gl.load_texture(resource_path(WelcomeConstants.TITLE_IMAGE.value), transpose = True)
        self.subtitle = gl.load_texture(resource_path(WelcomeConstants.SUBTITLE_IMAGE.value), transpose = True)
        self.eula_1 = gl.load_texture(resource_path(WelcomeConstants.EULA_PART1_IMAGE.value), transpose = True)
        self.eula_2 = gl.load_texture(resource_path(WelcomeConstants.EULA_PART2_IMAGE.value), transpose = True)

        for const in FeatureImageConstants:
            self.icon_textures[const.name] = gl.load_texture(resource_path(const.value), transpose = True)

        for const in FeatureTextConstants:
            self.text_textures[const.name] = gl.load_texture(resource_path(const.value), transpose = True)


    def get_data(self):
        return 

    def draw_hero_icon(self, float_offset: float):
        # Draw hero icon (truly centered horizontally)
        icon_x = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value // 2) - (WelcomeConstants.HERO_ICON_SIZE.value // 2)
        icon_y = ViewConstants.CARD_Y.value + WelcomeConstants.HERO_ICON_Y_OFFSET.value + float_offset

        # Draw palm tree background (behind hero icon, larger to show leaves around edges)
        palm_x = icon_x + WelcomeConstants.PALM_TREE_OFFSET_X.value
        palm_y = icon_y + WelcomeConstants.PALM_TREE_OFFSET_Y.value
        draw_texture(
            self.palm_tree_texture[0],
            palm_x,
            palm_y,
            WelcomeConstants.PALM_TREE_SIZE.value,
            WelcomeConstants.PALM_TREE_SIZE.value
        )

        # Icon emoji (centered, drawn on top of palm tree)
        draw_texture(
            self.hero_icon[0],
            icon_x,
            icon_y,
            WelcomeConstants.HERO_ICON_SIZE.value,
            WelcomeConstants.HERO_ICON_SIZE.value
        )

    def draw_title(self, offsets: float):
        self.TITLE_WIDTH = self.title[1].width
        self.TITLE_X = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value // 2) - (self.TITLE_WIDTH // 2)
        title_x = self.TITLE_X
        title_y = ViewConstants.CARD_Y.value + WelcomeConstants.TITLE_Y_OFFSET.value

        # Draw title as texture
        draw_texture(
            self.title[0],
            title_x,
            title_y,
            self.TITLE_WIDTH,
            self.title[1].height
        )

    def draw_subtitle(self, offsets: float):
        # Draw subtitle as texture
        self.SUBTITLE_WIDTH = self.subtitle[1].width/WelcomeConstants.SUBTITLE_SCALE.value
        self.TITLE_CENTER = self.TITLE_X - (self.TITLE_WIDTH / 2)
        self.SUBTITLE_X = self.TITLE_X - self.SUBTITLE_WIDTH // 2 + (self.TITLE_WIDTH // 2) 

        subtitle_x = self.SUBTITLE_X
        subtitle_y = ViewConstants.CARD_Y.value + WelcomeConstants.SUBTITLE_Y_OFFSET.value

        draw_texture(
            self.subtitle[0],
            subtitle_x,
            subtitle_y,
            self.SUBTITLE_WIDTH,
            self.subtitle[1].height/WelcomeConstants.SUBTITLE_SCALE.value
        )

    def draw_eula(self):

        # Calculate widths
        before_width = self.eula_1[1].width/WelcomeConstants.EULA_IMG_SCALE.value
        link_width = self.eula_2[1].width/WelcomeConstants.EULA_IMG_SCALE.value
        full_width = before_width + link_width


        # Center the entire text
        start_x = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value - full_width) // 2
        eula_y = ViewConstants.CARD_Y.value + WelcomeConstants.EULA_Y_OFFSET.value

        # Draw "By using Spend-aholic, you agree to the " as texture
        draw_texture(
            self.eula_1[0],
            start_x,
            eula_y,
            before_width,
            self.eula_1[1].height/WelcomeConstants.EULA_IMG_SCALE.value
        )

        # Draw "end user license agreement." as texture
        link_x = start_x + before_width
        draw_texture(
            self.eula_2[0],
            link_x,
            eula_y,
            link_width,
            self.eula_2[1].height/WelcomeConstants.EULA_IMG_SCALE.value
        )

        # Store EULA link bounds for click detection (only the link text is clickable)
        self.eula_x = link_x
        self.eula_y = eula_y
        self.eula_width = link_width
        self.eula_height = self.eula_2[1].height

    def draw(self):
        """Show the welcome screen with modern premium design."""
        # White card is drawn by background.py, just draw content

        # Calculate floating animation offset
        elapsed = time.time() - self.start_time
        float_offset = math.sin(elapsed * 2) * 5  # Float up/down 5 pixels
        offsets = get_offsets(WelcomeConstants.THICKNESS.value)

        self.draw_hero_icon(float_offset)

        # Draw title as texture
        self.draw_title(offsets)

        # Draw subtitle as texture
        self.draw_subtitle(offsets)

        # Draw feature cards in 3x2 grid
        self._draw_feature_cards()

        # Draw EULA text at bottom
        self.draw_eula()

    def _draw_feature_cards(self):
        """Draw the grid of feature cards."""
        
        card_width = WelcomeConstants.FEATURE_CARD_WIDTH.value
        card_height = WelcomeConstants.FEATURE_CARD_HEIGHT.value
        gap = WelcomeConstants.FEATURE_CARD_GAP.value

        # Calculate grid start position (centered)
        grid_width = (card_width * 3) + (gap * 2)
        start_x = ViewConstants.CARD_X.value + (ViewConstants.CARD_WIDTH.value - grid_width) // 2
        start_y = ViewConstants.CARD_Y.value + WelcomeConstants.FEATURES_START_Y.value

   
        for idx, (title, texture) in enumerate(self.icon_textures.items()):

            row = idx // 3
            col = idx % 3

            x = start_x + (col * (card_width + gap))
            y = start_y + (row * (card_height + gap))

            # Feature card background
            draw_rect(
                x,
                y,
                card_width,
                card_height,
                WelcomeConstants.FEATURE_CARD_BG.value
            )

            icon_width = texture[1].width // WelcomeConstants.FEATURE_ICON_SCALE.value
            icon_height = texture[1].height // WelcomeConstants.FEATURE_ICON_SCALE.value
            icon_y = y + 10
            # Calculate icon dimensions and position first (used for title centering)
            if title in (FeatureImageConstants.FEATURE_VIDEOS_IMAGE.name):
                icon_width = icon_width * 1.2
                icon_height = icon_height * 1.2

            elif title in (FeatureImageConstants.FEATURE_PDF_IMAGE.name):
                icon_width = icon_width * 1.3
                icon_height = icon_height * 1.3

            elif title in (FeatureImageConstants.FEATURE_WORD_IMAGE.name):
                icon_width = icon_width * 1.2
                icon_height = icon_height * 1.2
                icon_y = y + 8 

            elif title in (FeatureImageConstants.FEATURE_SPREADSHEETS_IMAGE.name):
                icon_y = y + 12

            icon_x = x + (card_width // 2) - (icon_width // 2)

            draw_texture(
                self.icon_textures[title][0],
                icon_x,
                icon_y,
                icon_width,
                icon_height
            )

            self.draw_feature_titles(title, icon_x, y, idx, icon_y - 5, icon_width, icon_height)

    def draw_feature_titles(self, title, icon_x, y, idx, icon_y, icon_width, icon_height):
            # Feature title as texture (centered over icon)
            # Map title to texture key
            icon_center_x = icon_x + (icon_width // 2)
            
            texture = self.text_textures[title]

            title_width = texture[1].width/WelcomeConstants.FEATURE_TITLE_IMG_SCALE.value * .9
            title_height = texture[1].height/WelcomeConstants.FEATURE_TITLE_IMG_SCALE.value *.9
            '''
            if title in (FeatureImageConstants.FEATURE_WORD_IMAGE.name):
                title_width = title_width * 0.9
                title_height = title_height * 0.9
            if title in (FeatureImageConstants.FEATURE_SPREADSHEETS_IMAGE.name):
                title_width = title_width * 0.9
                title_height = title_height * 0.9
            '''

            text_center_width = (title_width // 2)

            title_x = icon_center_x - text_center_width
            title_y = y - WelcomeConstants.FEATURE_TEXT_Y_OFFSET.value



            # Draw feature title as texture
            draw_texture(
                texture[0],
                title_x,
                title_y,
                title_width,
                title_height
            )




    def handle_click(self, x: float, y: float) -> str:
        """Check if user clicked on something.

        Args:
            x: Where they clicked left-to-right
            y: Where they clicked top-to-bottom

        Returns:
            View name to switch to, or None
        """
        # Check if EULA text was clicked
        if hasattr(self, 'eula_x'):
            if (self.eula_x <= x <= self.eula_x + self.eula_width and
                self.eula_y <= y <= self.eula_y + self.eula_height):
                return "Eula"
        return None

    def handle_mouse_move(self, x: float, y: float):
        """Check if mouse moved over something (nothing here needs to know).

        Args:
            x: Where mouse is left-to-right
            y: Where mouse is top-to-bottom
        """
        pass  # Do nothing - this page doesn't care where the mouse is

    def handle_scroll(self, yoffset: float):
        """Check if user scrolled up or down (nothing to scroll here).
        
        Args:
            yoffset: How much they scrolled
        """
        pass  # Do nothing - this page doesn't scroll

    def handle_key(self, key, scancode, action, mods, window=None):
        """Check if user pressed a key (nothing here needs keys).

        Args:
            key: Which key they pressed
            scancode: Computer's number for that key
            action: Did they press down or let go
            mods: Were they holding Shift, Ctrl, etc.
        """
        pass  # Do nothing - this page doesn't use keyboard


