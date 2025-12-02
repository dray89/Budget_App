from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from data_table_view import DataTableView
from column_names import DBColumnNames
from mock_data_source import MockDataSource
from transaction_repository import TransactionRepository
from dropdown import Dropdown, DropdownConstants
from selectable_list import SelectableList, SelectableListConstants
from datetime import datetime
import gl_wrapper as gl
import glfw_wrapper as glfw
import numpy as np
import pandas as pd


class CategoryEditorConstants(Enum):
    """Category Editor screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Edit Categories"
    TITLE_BOTTOM_MARGIN = 30

    # Section headers
    SECTION_HEADER_SIZE = 18
    RECATEGORIZE_SECTION_TEXT = "Recategorize Transactions"

    # Dropdown
    DROPDOWN_WIDTH = 200
    DROPDOWN_MARGIN_BOTTOM = 20
    DROPDOWN_SPACING = 20
    INPUT_BOX_WIDTH = 200
    INPUT_BOX_SPACING = 20

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    SECTION_HEADER_COLOR = (21, 101, 192, 255)

    BOTTOM_PADDING = 50
    START_Y = 40

    DROPDOWN_PADDING = 20

    # Search bar
    SEARCH_BAR_WIDTH = 200
    SEARCH_BAR_HEIGHT = 30
    SEARCH_BAR_PADDING = 10
    SEARCH_BAR_TEXT_SIZE = 13
    SEARCH_BAR_BG = (1, 1, 1, 1)
    SEARCH_BAR_BORDER = (0.7, 0.7, 0.7, 1)
    SEARCH_BAR_TEXT_COLOR = (45, 55, 72, 255)
    SEARCH_BAR_PLACEHOLDER = "Search merchants..."
    SEARCH_BAR_PLACEHOLDER_COLOR = (160, 174, 192, 255)
    SEARCH_BAR_MARGIN_BOTTOM = 20

    # Submit button
    SUBMIT_BTN_TEXT = "Submit"
    SUBMIT_BTN_WIDTH = 120
    SUBMIT_BTN_HEIGHT = 40
    SUBMIT_BTN_TEXT_SIZE = 16
    SUBMIT_BTN_TEXT_THICKNESS = 1
    SUBMIT_BTN_TEXT_COLOR = (255, 255, 255, 255)
    SUBMIT_BTN_SHADOW_COLOR = (49, 126, 241, 255)
    SUBMIT_BTN_MARGIN_TOP = 30 

    # More button
    MORE_BTN_HEIGHT = 30
    MORE_BTN_TEXT = "More"
    MORE_BTN_TEXT_SIZE = 13
    MORE_BTN_TEXT_COLOR = (21, 101, 192, 255)
    MORE_BTN_WIDTH = 100

    START_X = ViewConstants.CARD_X.value + START_X_OFFSET

    BORDER_WIDTH = 2
    PADDING = 30

class CategoryEditor(DataTableView):
    """Category Editor view for recategorizing transactions."""

    def __init__(self, background=None):
        """Initialize the category editor view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()

        # Load all transactions from data source
        data_source = MockDataSource()
        self.transactions = None
        self.merchant_categories = data_source.merchant_categories

        # Input box for "Other" category
        self.custom_category_text = ""
        self.show_input_box = False

        # Input box for "Other" merchant
        self.custom_merchant_text = ""
        self.show_merchant_input_box = False

        self.start_y = CategoryEditorConstants.START_Y.value
        self.category_dropdown = None
        self.merchant_list = None
        self.dropdown_x = ViewConstants.CARD_X.value + CategoryEditorConstants.START_X_OFFSET.value
        self.submit_btn_bounds = None
        self.search_text = ""
        self.all_merchants = []
        self.search_bar_focused = False
        self.transaction_repository = TransactionRepository()
        self.more_btn_bounds = None

    def get_categories(self, transactions):
        # Get unique categories for dropdown

        categories = [x.replace("_", " ") for x in transactions]
        categories = [x.title() for x in categories]
        self.categories = sorted(categories)

        self.categories.insert(-1, "Other")
        self.categories = sorted(self.categories)

        # Create dropdown (y will be set in draw)
        self.category_dropdown = Dropdown(
            x=self.dropdown_x,
            y=self.start_y,
            width=CategoryEditorConstants.DROPDOWN_WIDTH.value,
            options=self.categories,
            selected_index=0
        )

    def get_merchants(self, merchants):
        # Get unique merchants for selectable list
        merchants = sorted(merchants)
        merchants.insert(-1, "Other")
        merchants = sorted(merchants)

        # Store all merchants for filtering
        self.all_merchants = merchants

        # Create merchant selectable list (y will be set in draw)
        self.merchant_list = SelectableList(
            x=self.dropdown_x,
            y=self.start_y,
            width=CategoryEditorConstants.DROPDOWN_WIDTH.value,
            options=self.get_filtered_merchants(),
            background=self.background
        )


    def get_filtered_merchants(self):
        """Filter merchants based on search text."""
        if not self.search_text:
            return self.all_merchants
        search_lower = self.search_text.lower()
        return [m for m in self.all_merchants if search_lower in m.lower()]

    def draw_search_bar(self):
        """Draw search bar for filtering merchants."""
        search_x = self.dropdown_x
        search_y = self.start_y

        # Draw background
        draw_rect(
            search_x,
            search_y,
            CategoryEditorConstants.SEARCH_BAR_WIDTH.value,
            CategoryEditorConstants.SEARCH_BAR_HEIGHT.value,
            CategoryEditorConstants.SEARCH_BAR_BG.value
        )

        # Draw border
        border_width = CategoryEditorConstants.BORDER_WIDTH.value
        border_color = CategoryEditorConstants.SEARCH_BAR_BORDER.value
        draw_rect(search_x, search_y, CategoryEditorConstants.SEARCH_BAR_WIDTH.value, border_width, border_color)
        draw_rect(search_x, search_y + CategoryEditorConstants.SEARCH_BAR_HEIGHT.value - border_width, CategoryEditorConstants.SEARCH_BAR_WIDTH.value, border_width, border_color)
        draw_rect(search_x, search_y, border_width, CategoryEditorConstants.SEARCH_BAR_HEIGHT.value, border_color)
        draw_rect(search_x + CategoryEditorConstants.SEARCH_BAR_WIDTH.value - border_width, search_y, border_width, CategoryEditorConstants.SEARCH_BAR_HEIGHT.value, border_color)

        # Draw text or placeholder
        text_x = search_x + CategoryEditorConstants.SEARCH_BAR_PADDING.value
        text_y = search_y + (CategoryEditorConstants.SEARCH_BAR_HEIGHT.value - CategoryEditorConstants.SEARCH_BAR_TEXT_SIZE.value) // 2

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, CategoryEditorConstants.SEARCH_BAR_TEXT_SIZE.value)

        if self.search_text:
            self.text_renderer.draw_text_over_image(
                self.search_text,
                text_x,
                text_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                CategoryEditorConstants.SEARCH_BAR_TEXT_COLOR.value
            )
        else:
            self.text_renderer.draw_text_over_image(
                CategoryEditorConstants.SEARCH_BAR_PLACEHOLDER.value,
                text_x,
                text_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                CategoryEditorConstants.SEARCH_BAR_PLACEHOLDER_COLOR.value
            )

        self.start_y += CategoryEditorConstants.SEARCH_BAR_HEIGHT.value + CategoryEditorConstants.SEARCH_BAR_MARGIN_BOTTOM.value

        # Store bounds for focus detection
        self.search_bar_bounds = (
            search_x,
            search_y,
            search_x + CategoryEditorConstants.SEARCH_BAR_WIDTH.value,
            search_y + CategoryEditorConstants.SEARCH_BAR_HEIGHT.value
        )

    def draw_recategorize_section(self):
        """Draw recategorize transactions section."""
        self.draw_section_header(
            CategoryEditorConstants.RECATEGORIZE_SECTION_TEXT.value,
            CategoryEditorConstants.SECTION_HEADER_SIZE.value,
            CategoryEditorConstants.START_X_OFFSET.value,
            CategoryEditorConstants.SECTION_HEADER_COLOR.value,
            CategoryEditorConstants.PADDING.value
        )

        # Draw search bar
        self.draw_search_bar()

        # Update merchant list with filtered merchants
        self.merchant_list.options = self.get_filtered_merchants()
        self.merchant_list.y = self.start_y

        # Recalculate height based on filtered options
        sorted_options = self.merchant_list.get_sorted_options()
        visible_items = min(len(sorted_options), self.merchant_list.items_to_show)
        self.merchant_list.height = visible_items * SelectableListConstants.ITEM_HEIGHT.value

        self.merchant_list.draw()

        self.start_y += self.merchant_list.height + CategoryEditorConstants.DROPDOWN_PADDING.value

        self.draw_more_btn(self.merchant_list.height)

        # Draw dropdown
        self.draw_dropdown_subtitle()

        self.category_dropdown.y = self.start_y

        self.category_dropdown.draw()

        self.other_input_box()

        self.start_y += self.category_dropdown.height + CategoryEditorConstants.DROPDOWN_PADDING.value

        self.draw_submit_button()

        self.start_y += CategoryEditorConstants.SUBMIT_BTN_HEIGHT.value

        self.category_dropdown.draw_list()


    def draw_submit_button(self):
        # Draw submit button
        self.start_y += CategoryEditorConstants.SUBMIT_BTN_MARGIN_TOP.value
        btn_x = CategoryEditorConstants.START_X.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, CategoryEditorConstants.SUBMIT_BTN_TEXT_SIZE.value)

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            self.start_y,
            CategoryEditorConstants.SUBMIT_BTN_WIDTH.value,
            CategoryEditorConstants.SUBMIT_BTN_HEIGHT.value,
            CategoryEditorConstants.SUBMIT_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            font,
            0,
            0,
            CategoryEditorConstants.SUBMIT_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.SUBMIT_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.SUBMIT_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.SUBMIT_BTN_SHADOW_COLOR.value
        )

        # Store button bounds for click detection
        self.submit_btn_bounds = (
            btn_x,
            self.start_y,
            btn_x + CategoryEditorConstants.SUBMIT_BTN_WIDTH.value,
            self.start_y + CategoryEditorConstants.SUBMIT_BTN_HEIGHT.value
        )

    def draw_dropdown_subtitle(self):
        text = "Assign a new category"
        # Draw input text
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, DropdownConstants.TEXT_SIZE.value)
        self.text_renderer.draw_text_over_image(
            text,
            CategoryEditorConstants.START_X.value,
            self.start_y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            DropdownConstants.TEXT_COLOR.value
        )

        self.start_y += DropdownConstants.TEXT_SIZE.value + 15

    def other_input_box(self):
        # Check if "Other" is selected
        selected_value = self.category_dropdown.get_selected_value()
        self.show_input_box = (selected_value == "Other")

        # Draw input box if "Other" is selected
        if self.show_input_box:
            input_x = self.category_dropdown.x + CategoryEditorConstants.DROPDOWN_WIDTH.value + CategoryEditorConstants.INPUT_BOX_SPACING.value
            input_y = self.category_dropdown.y

            # Draw input box background
            draw_rect(
                input_x,
                input_y,
                CategoryEditorConstants.INPUT_BOX_WIDTH.value,
                DropdownConstants.DROPDOWN_HEIGHT.value,
                DropdownConstants.DROPDOWN_BG.value
            )

            # Draw input box border
            border_width = DropdownConstants.BORDER_WIDTH.value
            border_color = DropdownConstants.DROPDOWN_BORDER.value
            draw_rect(input_x, input_y, CategoryEditorConstants.INPUT_BOX_WIDTH.value, border_width, border_color)
            draw_rect(input_x, input_y + DropdownConstants.DROPDOWN_HEIGHT.value - border_width, CategoryEditorConstants.INPUT_BOX_WIDTH.value, border_width, border_color)
            draw_rect(input_x, input_y, border_width, DropdownConstants.DROPDOWN_HEIGHT.value, border_color)
            draw_rect(input_x + CategoryEditorConstants.INPUT_BOX_WIDTH.value - border_width, input_y, border_width, DropdownConstants.DROPDOWN_HEIGHT.value, border_color)

            # Draw input text
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, DropdownConstants.TEXT_SIZE.value)
            self.text_renderer.draw_text_over_image(
                self.custom_category_text,
                input_x + DropdownConstants.DROPDOWN_PADDING.value,
                input_y + DropdownConstants.DROPDOWN_PADDING.value,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                DropdownConstants.TEXT_COLOR.value
            )

        

    def draw(self):
        """Draw the category editor view."""
        self.start_y = CategoryEditorConstants.START_Y.value
        self.draw_title(
            CategoryEditorConstants.TITLE_TEXT.value,
            CategoryEditorConstants.TITLE_SIZE.value,
            CategoryEditorConstants.START_X_OFFSET.value,
            CategoryEditorConstants.TEXT_PRIMARY.value,
            CategoryEditorConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_recategorize_section()
       

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        # Check submit button click
        if self.submit_btn_bounds:
            x1, y1, x2, y2 = self.submit_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.handle_submit()
                return None

        # Check search bar click
        if hasattr(self, 'search_bar_bounds'):
            x1, y1, x2, y2 = self.search_bar_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.search_bar_focused = True
                return None
            else:
                self.search_bar_focused = False

        # Check More button click
        if self.more_btn_bounds:
            x1, y1, x2, y2 = self.more_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.merchant_list.items_to_show += SelectableListConstants.ITEMS_PER_PAGE.value
                return None

        # Handle dropdown and list clicks
        self.category_dropdown.handle_click(x, y)
        self.merchant_list.handle_click(x, y)

        return None

    def handle_submit(self):
        """Handle submit button click."""
        # Get selected category
        selected_category = self.category_dropdown.get_selected_value()
        if selected_category == "Other":
            selected_category = self.custom_category_text

        # Get selected merchants
        selected_merchants = self.merchant_list.get_selected_values()

        if not selected_merchants or not selected_category:
            return

        # Update category in database
        rows_updated = self.transaction_repository.update_category_by_merchant(
            selected_merchants,
            selected_category
        )

        # Clear selections after submit
        self.merchant_list.selected_values.clear()
        self.search_text = ""

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        # Handle dropdown and list hover
        self.category_dropdown.handle_mouse_move(x, y)
        self.merchant_list.handle_mouse_move(x, y)

    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        if action == glfw.PRESS or action == glfw.REPEAT:
            # Handle search bar input if focused
            if self.search_bar_focused:
                if key == glfw.KEY_BACKSPACE:
                    self.search_text = self.search_text[:-1]
                elif key == glfw.KEY_ENTER:
                    self.search_bar_focused = False
                elif 32 <= key <= 126:
                    self.search_text += chr(key)
                return

            # Handle custom category input if input box is visible
            if self.show_input_box:
                if key == glfw.KEY_BACKSPACE:
                    self.custom_category_text = self.custom_category_text[:-1]
                elif key == glfw.KEY_ENTER:
                    pass
                elif 32 <= key <= 126:
                    self.custom_category_text += chr(key)

    def draw_more_btn(self, list_height):
        width = CategoryEditorConstants.MORE_BTN_WIDTH.value
        height = CategoryEditorConstants.MORE_BTN_HEIGHT.value
        text_size = CategoryEditorConstants.MORE_BTN_TEXT_SIZE.value

        # Draw More button if there are more items
        sorted_options = self.merchant_list.get_sorted_options()
        if len(sorted_options) > self.merchant_list.items_to_show:
            more_btn_x = self.dropdown_x
            more_btn_y = self.start_y
            more_btn_text = CategoryEditorConstants.MORE_BTN_TEXT.value
            font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
            text_width = calculate_text_width(more_btn_text, text_size, font)
            text_x = width / 2 - text_width / 2

            # Draw More button with cutout effect
            draw_button_cutout(
                self.text_renderer,
                self.background.texture_id,
                more_btn_x,
                more_btn_y,
                width,
                height,
                more_btn_text,
                text_width,
                font,
                text_x,
                (height - text_size) // 2,
                text_size,
                1,
                (255, 255, 255, 255),
                (80, 80, 80, 255)
            )

            self.more_btn_bounds = (more_btn_x, more_btn_y, more_btn_x + width, more_btn_y + height)
            self.start_y += height + CategoryEditorConstants.DROPDOWN_PADDING.value 
        else:
            self.more_btn_bounds = None
            self.start_y += CategoryEditorConstants.DROPDOWN_PADDING.value