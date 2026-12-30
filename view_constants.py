from enum import Enum


class ViewConstants(Enum):
    """Standard constants for all views with card layout."""
    # Application
    APP_NAME = "Spend-a-holic"

    # Window dimensions (source of truth)
    WINDOW_WIDTH = 1024
    WINDOW_HEIGHT = 768
    SIDEBAR_WIDTH = 160

    # Layout calculations
    BORDER_SIZE = 20  # Border around the white card
    BG_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH

    # Card dimensions (same calculation for all views)
    CARD_X = SIDEBAR_WIDTH + BORDER_SIZE
    CARD_Y = BORDER_SIZE
    CARD_WIDTH = BG_WIDTH - (BORDER_SIZE * 2)
    CARD_HEIGHT = WINDOW_HEIGHT - (BORDER_SIZE * 2)

    # Card appearance
    CARD_BG = (1, 1, 1, 1)  # White
    SHADOW_LAYERS = 3
    SHADOW_COLOR =  (32/255, 160/255, 140/255, 255) # Dark teal with variable alpha

    # Typography
    FONT_TYPE = "verdana.ttf"  # Default font for all text rendering

class AppConstants(Enum):
    """Application-wide configuration constants."""
    # Scrolling
    SCROLL_SPEED = 30  # Pixels per scroll tick

    # Scrollbar styling
    SCROLLBAR_WIDTH = 12
    SCROLLBAR_MARGIN = 5  # Margin from card edge
    SCROLLBAR_MIN_THUMB_HEIGHT = 30  # Minimum thumb height in pixels
    SCROLLBAR_VERTICAL_MARGIN = 10  # Top and bottom margin for scrollbar track
    SCROLLBAR_TRACK_COLOR = (0.9, 0.9, 0.9, 0.5)  # Light gray
    SCROLLBAR_THUMB_COLOR = (0.6, 0.6, 0.6, 0.8)  # Darker gray
