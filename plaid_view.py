from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
from plaid_link_manager import PlaidLinkManager
import gl_wrapper as gl
import numpy as np
import pandas as pd


class PlaidConstants(Enum):
    """Plaid connection screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 80
    CONTENT_WIDTH = 640

    # Title
    TITLE_Y = 40
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Connect Bank Account"

    # Instructions
    INSTRUCTIONS_Y = 100
    INSTRUCTIONS_SIZE = 14
    INSTRUCTIONS_TEXT = "Link your bank account to automatically sync transactions and balances."

    # Connected accounts section
    ACCOUNTS_TITLE_Y = 160
    ACCOUNTS_TITLE_SIZE = 18
    ACCOUNTS_TITLE_TEXT = "Connected Accounts"

    ACCOUNTS_LIST_START_Y = 200
    ACCOUNT_ROW_HEIGHT = 80
    ACCOUNT_ROW_PADDING = 15

    # Account card
    ACCOUNT_CARD_WIDTH = 640
    ACCOUNT_CARD_HEIGHT = 70
    ACCOUNT_CARD_RADIUS = 8
    ACCOUNT_INSTITUTION_SIZE = 16
    ACCOUNT_NAME_SIZE = 14
    ACCOUNT_STATUS_SIZE = 12

    # Button
    CONNECT_BTN_Y = 450
    CONNECT_BTN_WIDTH = 200
    CONNECT_BTN_HEIGHT = 50
    CONNECT_BTN_RADIUS = 8
    CONNECT_BTN_TEXT = "Connect New Account"
    CONNECT_BTN_TEXT_SIZE = 14

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    TEXT_SUCCESS = (34, 139, 34, 255)
    TEXT_ERROR = (197, 48, 48, 255)
    BUTTON_BG = (21, 101, 192, 255)
    BUTTON_TEXT = (255, 255, 255, 255)
    BUTTON_HOVER = (30, 120, 220, 255)
    BUTTON_DISABLED = (140, 165, 195, 255)
    ACCOUNT_CARD_BG = (0.98, 0.98, 0.98, 1)
    CARD_BORDER = (0.9, 0.9, 0.9, 1)

    # Back button
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 20
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "WELCOME"

    # Status messages
    STATUS_MESSAGE_Y = 550
    STATUS_MESSAGE_SIZE = 12


class PlaidView:
    """Plaid connection view for linking bank accounts."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the Plaid view.

        Args:
            income: Income data as DataFrame
            expenses: Expenses data as DataFrame
            planned_expenses: Planned expenses data as DataFrame
            background: The shared Background instance for text cutout effects
        """
        data = None
        self.background = background
        self.text_renderer = TextRenderer()
        self.income = income if income is not None else pd.DataFrame()
        self.expenses = expenses if expenses is not None else pd.DataFrame()
        self.data = data or {'accounts': [], 'status': '', 'status_type': 'info'}
        self.hover_connect_btn = False
        self.link_manager = PlaidLinkManager()
        self.access_tokens = []

        # Load back button
        self.back_btn_texture = gl.load_texture(
            resource_path(PlaidConstants.BACK_BTN_ICON.value),
            transpose=True
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + PlaidConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = PlaidConstants.BACK_BTN_Y_OFFSET.value

        # Connect button bounds
        self.connect_btn_x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value
        self.connect_btn_y = self._compute_connect_btn_y()

    def get_data(self):
        """Get current Plaid data."""
        return self.data

    def update_data(self, data: dict):
        """Update Plaid connection data.

        Args:
            data: Dictionary containing accounts and status
        """
        self.data = data

    def draw_title(self):
        """Draw the title."""
        x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + PlaidConstants.TITLE_Y.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.TITLE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            PlaidConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.TEXT_PRIMARY.value
        )

    def draw_instructions(self):
        """Draw instruction text."""
        x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + PlaidConstants.INSTRUCTIONS_Y.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.INSTRUCTIONS_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            PlaidConstants.INSTRUCTIONS_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.TEXT_SECONDARY.value
        )

    def draw_accounts_section_title(self):
        """Draw connected accounts section title."""
        x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + PlaidConstants.ACCOUNTS_TITLE_Y.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.ACCOUNTS_TITLE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            PlaidConstants.ACCOUNTS_TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.TEXT_PRIMARY.value
        )

    def draw_account_card(self, account: dict, y: float):
        """Draw a single connected account card.

        Args:
            account: Account dictionary with name and institution
            y: Y position for the card
        """
        x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value
        padding = PlaidConstants.ACCOUNT_ROW_PADDING.value

        # Card background
        draw_rect(
            x,
            y,
            PlaidConstants.ACCOUNT_CARD_WIDTH.value,
            PlaidConstants.ACCOUNT_CARD_HEIGHT.value,
            PlaidConstants.ACCOUNT_CARD_BG.value
        )

        # Institution name
        institution = account.get('institution', 'Unknown Bank')

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.ACCOUNT_INSTITUTION_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            institution,
            x + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.TEXT_PRIMARY.value
        )

        # Account name and mask
        account_name = account.get('name', 'Checking')
        account_mask = account.get('mask', '****')
        account_text = f"{account_name} ••{account_mask}"

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.ACCOUNT_NAME_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            account_text,
            x + padding,
            y + padding + 25,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.TEXT_SECONDARY.value
        )

        # Status
        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.ACCOUNT_STATUS_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            "Connected",
            x + PlaidConstants.ACCOUNT_CARD_WIDTH.value - 100,
            y + padding + 10,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.TEXT_SUCCESS.value
        )

    def draw_connected_accounts(self):
        """Draw all connected account cards."""
        accounts = self.data.get('accounts', [])
        start_y = ViewConstants.CARD_Y.value + PlaidConstants.ACCOUNTS_LIST_START_Y.value

        if not accounts:
            # Show "no accounts" message
            x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value

            self.text_renderer.get_font(
                ViewConstants.FONT_TYPE.value,
                PlaidConstants.INSTRUCTIONS_SIZE.value
            )

            self.text_renderer.draw_text_over_image(
                "No accounts connected yet.",
                x,
                start_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                PlaidConstants.TEXT_SECONDARY.value
            )
            return

        for idx, account in enumerate(accounts):
            card_y = start_y + (idx * PlaidConstants.ACCOUNT_ROW_HEIGHT.value)
            self.draw_account_card(account, card_y)

    def _compute_connect_btn_y(self) -> float:
        """Keep connect button below connected accounts list."""
        accounts = self.data.get('accounts', [])
        list_bottom = (
            PlaidConstants.ACCOUNTS_LIST_START_Y.value
            + (len(accounts) * PlaidConstants.ACCOUNT_ROW_HEIGHT.value)
            + 20
        )
        return ViewConstants.CARD_Y.value + max(PlaidConstants.CONNECT_BTN_Y.value, list_bottom)

    def _poll_link_events(self):
        """Consume background Plaid Link events safely on the main thread."""
        for event in self.link_manager.poll_events():
            event_type = event.get('type')
            if event_type == 'status':
                self.data['status'] = event.get('message', '')
                self.data['status_type'] = 'info'
            elif event_type == 'error':
                self.data['status'] = event.get('message', 'Plaid connection error.')
                self.data['status_type'] = 'error'
            elif event_type == 'success':
                existing_ids = {
                    a.get('account_id')
                    for a in self.data.get('accounts', [])
                    if a.get('account_id')
                }
                for acct in event.get('accounts', []):
                    acct_id = acct.get('account_id')
                    if acct_id and acct_id in existing_ids:
                        continue
                    self.data.setdefault('accounts', []).append(acct)
                    if acct_id:
                        existing_ids.add(acct_id)
                access_token = event.get('access_token')
                if access_token:
                    self.access_tokens.append({
                        'item_id': event.get('item_id'),
                        'institution': event.get('institution'),
                        'access_token': access_token,
                    })
                self.data['status'] = event.get('message', 'Account connected.')
                self.data['status_type'] = 'success'
        self.connect_btn_y = self._compute_connect_btn_y()

    def draw_connect_button(self):
        """Draw the connect new account button."""
        # Button background
        if self.link_manager.is_active:
            btn_color = PlaidConstants.BUTTON_DISABLED.value
            btn_text = "Connecting..."
            text_offset = 50
        else:
            btn_color = PlaidConstants.BUTTON_HOVER.value if self.hover_connect_btn else PlaidConstants.BUTTON_BG.value
            btn_text = PlaidConstants.CONNECT_BTN_TEXT.value
            text_offset = 80
        btn_color_normalized = tuple(c / 255 if c > 1 else c for c in btn_color)

        draw_rect(
            self.connect_btn_x,
            self.connect_btn_y,
            PlaidConstants.CONNECT_BTN_WIDTH.value,
            PlaidConstants.CONNECT_BTN_HEIGHT.value,
            btn_color_normalized
        )

        # Button text
        text_x = self.connect_btn_x + (PlaidConstants.CONNECT_BTN_WIDTH.value // 2) - text_offset
        text_y = self.connect_btn_y + (PlaidConstants.CONNECT_BTN_HEIGHT.value // 2) - 7

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.CONNECT_BTN_TEXT_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            btn_text,
            text_x,
            text_y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            PlaidConstants.BUTTON_TEXT.value
        )

    def draw_status_message(self):
        """Draw status message if any."""
        status = self.data.get('status', '')
        if not status:
            return

        x = ViewConstants.CARD_X.value + PlaidConstants.START_X_OFFSET.value
        y = self.connect_btn_y + PlaidConstants.CONNECT_BTN_HEIGHT.value + 30

        status_type = self.data.get('status_type', 'info')
        if status_type == 'success':
            color = PlaidConstants.TEXT_SUCCESS.value
        elif status_type == 'error':
            color = PlaidConstants.TEXT_ERROR.value
        else:
            color = PlaidConstants.TEXT_SECONDARY.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            PlaidConstants.STATUS_MESSAGE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            status,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            color
        )

    def draw_back_button(self):
        """Draw the back button."""
        from helpers import draw_texture
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            PlaidConstants.BACK_BTN_WIDTH.value,
            PlaidConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the Plaid connection view."""
        self._poll_link_events()
        self.draw_back_button()
        self.draw_title()
        self.draw_instructions()
        self.draw_accounts_section_title()
        self.draw_connected_accounts()
        self.draw_connect_button()
        self.draw_status_message()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of content
        """
        accounts = self.data.get('accounts', [])
        return (
            PlaidConstants.ACCOUNTS_LIST_START_Y.value +
            (len(accounts) * PlaidConstants.ACCOUNT_ROW_HEIGHT.value) +
            200  # Space for button and status
        )

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        # Check back button click
        if (self.back_btn_x <= x <= self.back_btn_x + PlaidConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + PlaidConstants.BACK_BTN_HEIGHT.value):
            return PlaidConstants.BACK_BTN_DEST.value

        # Check connect button click
        if (self.connect_btn_x <= x <= self.connect_btn_x + PlaidConstants.CONNECT_BTN_WIDTH.value and
            self.connect_btn_y <= y <= self.connect_btn_y + PlaidConstants.CONNECT_BTN_HEIGHT.value):
            if self.link_manager.is_active:
                self.data['status'] = "Plaid Link is already open in your browser."
                self.data['status_type'] = 'info'
            else:
                self.link_manager.start_link_flow()
                self.data['status'] = "Starting Plaid Link..."
                self.data['status_type'] = 'info'
            return None

        return None

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement for hover effects."""
        # Check if hovering over connect button
        self.hover_connect_btn = (
            self.connect_btn_x <= x <= self.connect_btn_x + PlaidConstants.CONNECT_BTN_WIDTH.value and
            self.connect_btn_y <= y <= self.connect_btn_y + PlaidConstants.CONNECT_BTN_HEIGHT.value
        )

    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        pass
