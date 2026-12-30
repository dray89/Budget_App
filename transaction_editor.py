from enum import Enum
from helpers import draw_rect, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from column_names import DBColumnNames
from mock_data_source import MockDataSource
from transaction_repository import TransactionRepository
from dropdown import Dropdown, DropdownConstants
from selectable_list import SelectableList, SelectableListConstants
from textbox import TextBox
from datetime import datetime
from glfw_wrapper import GLFWConstants
import gl_wrapper as gl
import glfw_wrapper as glfw
import numpy as np
import pandas as pd
from render_text import TextRenderer

 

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
    SEARCH_BAR_PLACEHOLDER = "Search items..."
    SEARCH_BAR_PLACEHOLDER_COLOR = (160, 174, 192, 255)
    SEARCH_BAR_MARGIN_BOTTOM = 20

    # Submit button
    SUBMIT_BTN_TEXT = "Submit"
    SUBMIT_BTN_WIDTH = 120
    SUBMIT_BTN_HEIGHT = 40
    SUBMIT_BTN_TEXT_SIZE = 18
    SUBMIT_BTN_TEXT_THICKNESS = 5
    SUBMIT_BTN_TEXT_COLOR = (255, 255, 255, 255)
    SUBMIT_BTN_SHADOW_COLOR = (130, 50, 30, 255)
    SUBMIT_BTN_MARGIN_TOP = 30

    # Toggle mode button
    TOGGLE_BTN_WIDTH = 180
    TOGGLE_BTN_HEIGHT = 40
    TOGGLE_BTN_TEXT_SIZE = 16
  
    TOGGLE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    TOGGLE_BTN_SHADOW_COLOR = (130, 50, 30, 255)
    TOGGLE_BTN_SPACING = 20 

    # Delete button
    DELETE_BTN_TEXT = "Delete"
    DELETE_BTN_CONFIRM_TEXT = "Confirm?"
    DELETE_BTN_WIDTH = 120
    DELETE_BTN_HEIGHT = 40
    DELETE_BTN_TEXT_SIZE = 18
    DELETE_BTN_TEXT_THICKNESS = 5
    DELETE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    DELETE_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta
    DELETE_BTN_CONFIRM_SHADOW_COLOR = (105, 24, 0, 255)  # Deeper reddish-orange
    DELETE_BTN_SPACING = 20

    # Inline Edit button (Transaction mode)
    EDIT_BTN_TEXT = "Edit"
    EDIT_BTN_WIDTH = 100
    EDIT_BTN_HEIGHT = 40
    EDIT_BTN_TEXT_SIZE = 18
    EDIT_BTN_TEXT_THICKNESS = 5
    EDIT_BTN_TEXT_COLOR = (255, 255, 255, 255)
    EDIT_BTN_SHADOW_COLOR = (130, 50, 30, 255)

    # Inline Edit panel Save / Cancel buttons
    SAVE_BTN_TEXT = "Save"
    SAVE_BTN_WIDTH = 110
    SAVE_BTN_HEIGHT = 36
    SAVE_BTN_TEXT_SIZE = 16
    SAVE_BTN_TEXT_THICKNESS = 5
    SAVE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    SAVE_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta

    CANCEL_BTN_TEXT = "Cancel"
    CANCEL_BTN_WIDTH = 110
    CANCEL_BTN_HEIGHT = 36
    CANCEL_BTN_TEXT_SIZE = 16
    CANCEL_BTN_TEXT_THICKNESS = 5
    CANCEL_BTN_TEXT_COLOR = (255, 255, 255, 255)
    CANCEL_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta

    EDIT_PANEL_HEIGHT = 270
    EDIT_PANEL_BG = (0.97, 0.97, 0.98, 1.0)
    EDIT_PANEL_BORDER = (0.82, 0.85, 0.89, 1.0)
    EDIT_STATUS_ERROR_COLOR = (130, 50, 30, 255)
    EDIT_STATUS_OK_COLOR = (32, 130, 115, 255)

    # More button
    MORE_BTN_HEIGHT = 30
    MORE_BTN_TEXT = "More"
    MORE_BTN_TEXT_SIZE = 14
    MORE_BTN_TEXT_COLOR = (21, 101, 192, 255)
    MORE_BTN_WIDTH = 100

    START_X = ViewConstants.CARD_X.value + START_X_OFFSET

    BORDER_WIDTH = 2
    PADDING = 30

class CategoryEditor:
    """Category Editor view for recategorizing transactions."""

    def __init__(self, background=None):
        """Initialize the category editor view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        
        self.background = background
        self.today = datetime.now()
        self.text_renderer = TextRenderer()

        # Input box for "Other" category
        self.custom_category_text = ""
        self.show_input_box = False

        # Input box for "Other" item
        self.custom_item_text = ""
        self.show_item_input_box = False

        self.start_y = CategoryEditorConstants.START_Y.value

        self.search_text = ""
        self.all_items = []
        self.search_bar_focused = False
        #self.transaction_repository = TransactionRepository()

        data_source = MockDataSource()
        self.transaction_repository = data_source.transaction_repository

        self.submit_btn_bounds = None
        self.more_btn_bounds = None
        self.toggle_mode_btn_bounds = None
        self.delete_btn_bounds = None
        self.delete_confirm_pending = False
        self.edit_btn_bounds = None
        self.save_edit_btn_bounds = None
        self.cancel_edit_btn_bounds = None
        self.editing_transaction_id = None
        self.edit_widgets = None
        self.edit_status_message = ""
        self.edit_status_is_error = False
        self.item_id_map = {}  # Maps display row string -> transaction_id
        self.category_dropdown = None
        self.item_list = None
        self.show_merchants = False
        self.row_height = SelectableListConstants.ITEM_HEIGHT.value
        self.num_rows = 0 

    @property
    def dropdown_x(self):
        return ViewConstants.CARD_X.value + CategoryEditorConstants.START_X_OFFSET.value

    def get_categories(self, transactions):
        # Get unique categories for dropdown

        categories = [x.replace("_", " ") for x in transactions if isinstance(x, str) and x.strip()]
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

    def sort_alphabetically(self, items):
        return sorted(items)

    def get_items(self, items, sort_alphabetically=True, include_other = True):
        # Get unique items for selectable list
        if include_other:
            items.insert(-1, "Other")

        if sort_alphabetically:
            items = self.sort_alphabetically(items)

        # Store all items for filtering
        self.all_items = [items]


        for item in self.all_items:
            
   
            options = self.get_filtered(item)

                
            # Create item selectable list (y will be set in draw)
            self.item_list = SelectableList(
                x=self.dropdown_x,
                y=self.start_y,
                width=CategoryEditorConstants.DROPDOWN_WIDTH.value,
                options=options,
                background=self.background
            )

    def get_filtered(self, data):
        """Filter items based on search text."""
        if not self.search_text:
            return data
        search_lower = self.search_text.lower()
        return [m for m in data if search_lower in m.lower()]

    def draw_search_bar(self):
        """Draw search bar for filtering items."""
        search_x = self.dropdown_x
        search_y = self.start_y
        self.searchbar_y = search_y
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
        # Draw search bar
        self.draw_search_bar()

        # Update item list with filtered items
        for item in self.all_items:
            self.item_list.options = self.get_filtered(item)

        self.item_list.y = self.start_y

        # Recalculate height based on filtered options
        sorted_options = self.item_list.get_sorted_options()
        visible_items = min(len(sorted_options), self.item_list.items_to_show)
        self.num_rows = visible_items

        self.item_list.height = visible_items * SelectableListConstants.ITEM_HEIGHT.value
        self.row_height = self.item_list.height

        self.item_list.draw()

        self.start_y += self.item_list.height + CategoryEditorConstants.DROPDOWN_PADDING.value

        self.draw_more_btn(self.item_list.height)

        

    def draw_dropdown(self):
        if self.show_merchants:
            # Merchant mode: keep category assignment dropdown & Submit button
            self.edit_btn_bounds = None
            self.save_edit_btn_bounds = None
            self.cancel_edit_btn_bounds = None
            self.delete_btn_bounds = None

            self.draw_dropdown_subtitle()
            self.category_dropdown.y = self.start_y
            self.category_dropdown.draw()
            self.other_input_box()

            self.start_y += self.category_dropdown.height + CategoryEditorConstants.DROPDOWN_PADDING.value

            self.draw_submit_button()
            self.draw_toggle_mode_button()
            self.start_y += CategoryEditorConstants.SUBMIT_BTN_HEIGHT.value

            self.category_dropdown.draw_list()
        else:
            # Transaction mode: hide category assignment, show Edit | Edit by Merchant | Delete
            self.submit_btn_bounds = None
            self.start_y += 10

            self.draw_edit_button()
            self.draw_toggle_mode_button()
            self.draw_delete_button()
            self.start_y += CategoryEditorConstants.EDIT_BTN_HEIGHT.value

            if self.editing_transaction_id and self.edit_widgets:
                self.draw_edit_panel()
            elif self.edit_status_message:
                self.start_y += 12
                self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, 13)
                color = (
                    CategoryEditorConstants.EDIT_STATUS_ERROR_COLOR.value
                    if self.edit_status_is_error
                    else CategoryEditorConstants.EDIT_STATUS_OK_COLOR.value
                )
                self.text_renderer.draw_text_over_image(
                    self.edit_status_message,
                    CategoryEditorConstants.START_X.value,
                    self.start_y,
                    ViewConstants.WINDOW_WIDTH.value,
                    ViewConstants.WINDOW_HEIGHT.value,
                    color,
                )
                self.start_y += 22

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

    def draw_edit_button(self):
        # Only shown in Transaction mode
        btn_x = CategoryEditorConstants.START_X.value
        btn_y = self.start_y
        font = self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            CategoryEditorConstants.EDIT_BTN_TEXT_SIZE.value,
        )

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            CategoryEditorConstants.EDIT_BTN_WIDTH.value,
            CategoryEditorConstants.EDIT_BTN_HEIGHT.value,
            CategoryEditorConstants.EDIT_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            font,
            0,
            0,
            CategoryEditorConstants.EDIT_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.EDIT_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.EDIT_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.EDIT_BTN_SHADOW_COLOR.value,
        )

        self.edit_btn_bounds = (
            btn_x,
            btn_y,
            btn_x + CategoryEditorConstants.EDIT_BTN_WIDTH.value,
            btn_y + CategoryEditorConstants.EDIT_BTN_HEIGHT.value,
        )

    def draw_toggle_mode_button(self):
        # Draw toggle mode button next to Submit (Merchant mode) or Edit (Transaction mode)
        leading_width = (
            CategoryEditorConstants.SUBMIT_BTN_WIDTH.value
            if self.show_merchants
            else CategoryEditorConstants.EDIT_BTN_WIDTH.value
        )
        btn_x = (
            CategoryEditorConstants.START_X.value
            + leading_width
            + CategoryEditorConstants.TOGGLE_BTN_SPACING.value
        )
        btn_y = self.start_y
        btn_text = "Edit by Merchant" if not self.show_merchants else "Edit by Transaction"

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, CategoryEditorConstants.SUBMIT_BTN_TEXT_SIZE.value)

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            CategoryEditorConstants.TOGGLE_BTN_WIDTH.value,
            CategoryEditorConstants.TOGGLE_BTN_HEIGHT.value,
            btn_text,
            ViewConstants.WINDOW_WIDTH.value,
            font,
            0,
            0,
            CategoryEditorConstants.SUBMIT_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.SUBMIT_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.TOGGLE_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.TOGGLE_BTN_SHADOW_COLOR.value
        )

        # Store button bounds for click detection
        self.toggle_mode_btn_bounds = (
            btn_x,
            btn_y,
            btn_x + CategoryEditorConstants.TOGGLE_BTN_WIDTH.value,
            btn_y + CategoryEditorConstants.TOGGLE_BTN_HEIGHT.value
        )


    def draw_delete_button(self):
        # Only show Delete button in Transaction mode (not Merchant mode)
        if self.show_merchants:
            self.delete_btn_bounds = None
            return

        btn_x = (
            CategoryEditorConstants.START_X.value
            + CategoryEditorConstants.EDIT_BTN_WIDTH.value
            + CategoryEditorConstants.TOGGLE_BTN_SPACING.value
            + CategoryEditorConstants.TOGGLE_BTN_WIDTH.value
            + CategoryEditorConstants.DELETE_BTN_SPACING.value
        )

        btn_y = self.start_y
        btn_text = (
            CategoryEditorConstants.DELETE_BTN_CONFIRM_TEXT.value
            if self.delete_confirm_pending
            else CategoryEditorConstants.DELETE_BTN_TEXT.value
        )
        shadow_color = (
            CategoryEditorConstants.DELETE_BTN_CONFIRM_SHADOW_COLOR.value
            if self.delete_confirm_pending
            else CategoryEditorConstants.DELETE_BTN_SHADOW_COLOR.value
        )

        font = self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            CategoryEditorConstants.DELETE_BTN_TEXT_SIZE.value,
        )

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            CategoryEditorConstants.DELETE_BTN_WIDTH.value,
            CategoryEditorConstants.DELETE_BTN_HEIGHT.value,
            btn_text,
            ViewConstants.WINDOW_WIDTH.value,
            font,
            0,
            0,
            CategoryEditorConstants.DELETE_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.DELETE_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.DELETE_BTN_TEXT_COLOR.value,
            shadow_color,
        )

        self.delete_btn_bounds = (
            btn_x,
            btn_y,
            btn_x + CategoryEditorConstants.DELETE_BTN_WIDTH.value,
            btn_y + CategoryEditorConstants.DELETE_BTN_HEIGHT.value,
        )

    def draw_edit_panel(self):
        """Draw inline full-field editor panel for the selected transaction."""
        self.start_y += 20
        panel_x = CategoryEditorConstants.START_X.value
        panel_y = self.start_y
        panel_w = 530
        panel_h = CategoryEditorConstants.EDIT_PANEL_HEIGHT.value - 20
        pad = 20

        # Panel background and border
        draw_rect(panel_x, panel_y, panel_w, panel_h, CategoryEditorConstants.EDIT_PANEL_BG.value)
        bw = 1
        bc = CategoryEditorConstants.EDIT_PANEL_BORDER.value
        draw_rect(panel_x, panel_y, panel_w, bw, bc)
        draw_rect(panel_x, panel_y + panel_h - bw, panel_w, bw, bc)
        draw_rect(panel_x, panel_y, bw, panel_h, bc)
        draw_rect(panel_x + panel_w - bw, panel_y, bw, panel_h, bc)

        label_font_size = 12
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, label_font_size)
        label_color = CategoryEditorConstants.TEXT_SECONDARY.value
        inner_x = panel_x + pad
        cur_y = panel_y + 14

        # Row 1: Date | Type | Amount
        self.text_renderer.draw_text_over_image("Date (YYYY-MM-DD)", inner_x, cur_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, label_color)
        self.text_renderer.draw_text_over_image("Type", inner_x + 170, cur_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, label_color)
        self.text_renderer.draw_text_over_image("Amount", inner_x + 340, cur_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, label_color)
        cur_y += 18

        date_box = self.edit_widgets["date"]
        type_dd = self.edit_widgets["txn_type"]
        amount_box = self.edit_widgets["amount"]
        date_box.x, date_box.y, date_box.width = inner_x, cur_y, 150
        type_dd.x, type_dd.y, type_dd.width = inner_x + 170, cur_y, 150
        amount_box.x, amount_box.y, amount_box.width = inner_x + 340, cur_y, 150
        date_box.draw()
        type_dd.draw()
        amount_box.draw()
        cur_y += 48

        # Row 2: Merchant
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, label_font_size)
        self.text_renderer.draw_text_over_image("Merchant", inner_x, cur_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, label_color)
        cur_y += 18
        merchant_box = self.edit_widgets["merchant"]
        merchant_box.x, merchant_box.y, merchant_box.width = inner_x, cur_y, 490
        merchant_box.draw()
        cur_y += 48

        # Row 3: Category (+ Other write-in box when selected)
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, label_font_size)
        self.text_renderer.draw_text_over_image("Category", inner_x, cur_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, label_color)
        cat_dd = self.edit_widgets["category"]
        show_other = (cat_dd.get_selected_value() == "Other")
        if show_other:
            self.text_renderer.draw_text_over_image("New Category", inner_x + 260, cur_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, label_color)
        cur_y += 18
        cat_dd.x, cat_dd.y, cat_dd.width = inner_x, cur_y, 240
        cat_dd.draw()
        if show_other:
            custom_box = self.edit_widgets["custom_category"]
            custom_box.x, custom_box.y, custom_box.width = inner_x + 260, cur_y, 230
            custom_box.draw()
        cur_y += 50

        # Row 4: Save / Cancel buttons
        save_x = inner_x
        cancel_x = save_x + CategoryEditorConstants.SAVE_BTN_WIDTH.value + 16
        save_font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, CategoryEditorConstants.SAVE_BTN_TEXT_SIZE.value)
        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            save_x,
            cur_y,
            CategoryEditorConstants.SAVE_BTN_WIDTH.value,
            CategoryEditorConstants.SAVE_BTN_HEIGHT.value,
            CategoryEditorConstants.SAVE_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            save_font,
            0,
            0,
            CategoryEditorConstants.SAVE_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.SAVE_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.SAVE_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.SAVE_BTN_SHADOW_COLOR.value,
        )
        self.save_edit_btn_bounds = (
            save_x,
            cur_y,
            save_x + CategoryEditorConstants.SAVE_BTN_WIDTH.value,
            cur_y + CategoryEditorConstants.SAVE_BTN_HEIGHT.value,
        )

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            cancel_x,
            cur_y,
            CategoryEditorConstants.CANCEL_BTN_WIDTH.value,
            CategoryEditorConstants.CANCEL_BTN_HEIGHT.value,
            CategoryEditorConstants.CANCEL_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            save_font,
            0,
            0,
            CategoryEditorConstants.CANCEL_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.CANCEL_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.CANCEL_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.CANCEL_BTN_SHADOW_COLOR.value,
        )
        self.cancel_edit_btn_bounds = (
            cancel_x,
            cur_y,
            cancel_x + CategoryEditorConstants.CANCEL_BTN_WIDTH.value,
            cur_y + CategoryEditorConstants.CANCEL_BTN_HEIGHT.value,
        )

        # Status / validation message next to buttons
        if self.edit_status_message:
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, 12)
            status_color = (
                CategoryEditorConstants.EDIT_STATUS_ERROR_COLOR.value
                if self.edit_status_is_error
                else CategoryEditorConstants.EDIT_STATUS_OK_COLOR.value
            )
            self.text_renderer.draw_text_over_image(
                self.edit_status_message,
                cancel_x + CategoryEditorConstants.CANCEL_BTN_WIDTH.value + 16,
                cur_y + 10,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                status_color,
            )

        # Draw open dropdown lists last so they float above inputs and buttons
        type_dd.draw_list()
        cat_dd.draw_list()

        self.start_y += panel_h


    def draw_dropdown_subtitle(self, text= "Assign a new category"):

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

    def draw_title(self, title_text, title_size, start_x_offset, text_color, title_bottom_margin):
        """Draw a view title.

        Args:
            title_text: Text to display
            title_size: Font size for title
            start_x_offset: X offset from card edge
            text_color: RGBA color tuple for text
            title_bottom_margin: Margin below title
        """
        x = ViewConstants.CARD_X.value + start_x_offset
        y = self.start_y

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, title_size)

        self.text_renderer.draw_text_over_image(
            title_text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            text_color
        )

        self.start_y += title_size + title_bottom_margin
        

    def draw(self):
        """Draw the category editor view."""
        self.start_y = CategoryEditorConstants.START_Y.value
        self.draw_title(
                self.title,
                CategoryEditorConstants.TITLE_SIZE.value,
                CategoryEditorConstants.START_X_OFFSET.value,
                CategoryEditorConstants.TEXT_PRIMARY.value,
                CategoryEditorConstants.TITLE_BOTTOM_MARGIN.value
            )

        self.draw_recategorize_section()
        self.draw_dropdown()

    def draw_actual(self):
        """Draw actual income section."""
        for subsection in self.subsections: 
            self.draw_section_header(
                subsection,
                CategoryEditorConstants.SECTION_HEADER_SIZE.value,
                CategoryEditorConstants.START_X_OFFSET.value,
                CategoryEditorConstants.SECTION_HEADER_COLOR.value

            )

            total_rows = len(self.income)
            income_to_show = self.income.head(self.actual_rows_to_show)

            if not income_to_show.empty:
                self.draw_data_rows(self.sections_list[0])
            

            # Draw Load More button if there are more rows
            has_more = total_rows > self.actual_rows_to_show
            self.actual_load_more_btn_bounds = self.draw_load_more_button(
                has_more,
                CategoryEditorConstants.START_X_OFFSET.value,
                CategoryEditorConstants.LOAD_MORE_BTN_WIDTH.value,
                CategoryEditorConstants.LOAD_MORE_BTN_HEIGHT.value,
                CategoryEditorConstants.LOAD_MORE_BTN_TEXT.value,
                CategoryEditorConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
                CategoryEditorConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
                CategoryEditorConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
                CategoryEditorConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
                CategoryEditorConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
                CategoryEditorConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
                CategoryEditorConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
            )

            # Draw Edit Categories button next to Load More button
            self.draw_edit_categories_button(self.actual_load_more_btn_bounds)

            self.start_y += CategoryEditorConstants.SECTION_SPACING.value

    def draw_scheduled(self):
        """Draw scheduled income section."""
        self.draw_section_header(
            self.scheduled_section_text,
            CategoryEditorConstants.SECTION_HEADER_SIZE.value,
            CategoryEditorConstants.START_X_OFFSET.value,
            CategoryEditorConstants.SECTION_HEADER_COLOR.value
        )

        total_rows = len(self.planned_income)
        income_to_show = self.planned_income.head(self.scheduled_rows_to_show)

        if not income_to_show.empty:
            self.draw_data_rows(self.sections_list[1])

        # Draw Load More button if there are more rows
        has_more = total_rows > self.scheduled_rows_to_show
        self.scheduled_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            CategoryEditorConstants.START_X_OFFSET.value,
            CategoryEditorConstants.LOAD_MORE_BTN_WIDTH.value,
            CategoryEditorConstants.LOAD_MORE_BTN_HEIGHT.value,
            CategoryEditorConstants.LOAD_MORE_BTN_TEXT.value,
            CategoryEditorConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            CategoryEditorConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            CategoryEditorConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            CategoryEditorConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

    def handle_delete(self):
        """Handle delete button click with a two-click confirmation."""
        if self.show_merchants or not self.item_list:
            self.delete_confirm_pending = False
            return

        selected_items = self.item_list.get_selected_values()
        transaction_ids = [
            self.item_id_map[item]
            for item in selected_items
            if item in self.item_id_map
        ]

        if not transaction_ids:
            self.delete_confirm_pending = False
            return

        # First click asks for confirmation; second click deletes
        if not self.delete_confirm_pending:
            self.delete_confirm_pending = True
            return

        self.transaction_repository.delete_transactions_by_ids(transaction_ids)

        # Reset state and refresh view from SQLite
        self.delete_confirm_pending = False
        self.item_list.selected_values.clear()
        self.search_text = ""
        self.load_data()

    def _parse_edit_date(self, date_str: str):
        """Parse date string in YYYY-MM-DD, MM/DD/YYYY, or MM-DD-YYYY format."""
        cleaned = date_str.strip()
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y"):
            try:
                return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
        return None

    def _unfocus_edit_textboxes(self):
        if not self.edit_widgets:
            return
        for key in ("date", "merchant", "amount", "custom_category"):
            self.edit_widgets[key].is_focused = False

    def handle_edit(self):
        """Open the inline edit panel pre-filled with the selected transaction."""
        if self.show_merchants or not self.item_list:
            return

        selected_items = self.item_list.get_selected_values()
        transaction_ids = [
            self.item_id_map[item]
            for item in selected_items
            if item in self.item_id_map
        ]

        if not transaction_ids:
            self.editing_transaction_id = None
            self.edit_widgets = None
            self.edit_status_message = "Select a transaction to edit."
            self.edit_status_is_error = True
            return

        txn_id = transaction_ids[0]
        txn = self.transaction_repository.get_transaction_by_id(txn_id)
        if not txn:
            self.edit_status_message = "Could not load transaction."
            self.edit_status_is_error = True
            return

        raw_date = str(txn.get(DBColumnNames.DATE.value) or "")
        raw_date = raw_date.split(" ")[0].split("T")[0]
        merchant = str(txn.get(DBColumnNames.MERCHANT_NAME.value) or "")
        amount = float(txn.get(DBColumnNames.AMOUNT.value) or 0.0)
        raw_cat = str(txn.get(DBColumnNames.CATEGORY_PRIMARY.value) or "")

        if "transfer" in raw_cat.lower():
            default_type = "Transfers"
        elif amount > 0:
            default_type = "Income"
        else:
            default_type = "Expenses"

        type_options = ["Income", "Expenses", "Transfers"]
        type_idx = type_options.index(default_type)

        cat_options = list(self.categories) if getattr(self, "categories", None) else ["Other"]
        if "Other" not in cat_options:
            cat_options.append("Other")
        display_cat = raw_cat.replace("_", " ").strip().title()
        if display_cat and display_cat not in cat_options:
            cat_options.append(display_cat)
            cat_options.sort()
        cat_idx = cat_options.index(display_cat) if display_cat in cat_options else cat_options.index("Other")

        self.editing_transaction_id = txn_id
        self.edit_status_message = ""
        self.edit_status_is_error = False
        self.search_bar_focused = False
        self.edit_widgets = {
            "date": TextBox(0, 0, 150, placeholder="YYYY-MM-DD", initial_value=raw_date, height=DropdownConstants.DROPDOWN_HEIGHT.value),
            "txn_type": Dropdown(x=0, y=0, width=150, options=type_options, selected_index=type_idx),
            "amount": TextBox(0, 0, 150, placeholder="0.00", initial_value=f"{abs(amount):.2f}", height=DropdownConstants.DROPDOWN_HEIGHT.value),
            "merchant": TextBox(0, 0, 490, placeholder="Merchant name", initial_value=merchant, height=DropdownConstants.DROPDOWN_HEIGHT.value),
            "category": Dropdown(x=0, y=0, width=240, options=cat_options, selected_index=cat_idx),
            "custom_category": TextBox(0, 0, 230, placeholder="New category...", initial_value="", height=DropdownConstants.DROPDOWN_HEIGHT.value),
        }

    def handle_save_edit(self):
        """Validate and persist inline edits to the selected transaction."""
        if not self.editing_transaction_id or not self.edit_widgets:
            return

        normalized_date = self._parse_edit_date(self.edit_widgets["date"].value)
        if not normalized_date:
            self.edit_status_message = "Invalid date format"
            self.edit_status_is_error = True
            return

        merchant = self.edit_widgets["merchant"].value.strip()
        if not merchant:
            self.edit_status_message = "Merchant required"
            self.edit_status_is_error = True
            return

        raw_amount = self.edit_widgets["amount"].value.strip().replace("$", "").replace(",", "")
        try:
            parsed_amount = float(raw_amount)
        except ValueError:
            self.edit_status_message = "Invalid amount"
            self.edit_status_is_error = True
            return

        cat_value = self.edit_widgets["category"].get_selected_value()
        if cat_value == "Other":
            cat_value = self.edit_widgets["custom_category"].value.strip()
            if not cat_value:
                self.edit_status_message = "Category required"
                self.edit_status_is_error = True
                return

        txn_type = self.edit_widgets["txn_type"].get_selected_value()
        if txn_type == "Expenses":
            parsed_amount = -abs(parsed_amount)
        elif txn_type == "Income":
            parsed_amount = abs(parsed_amount)
        elif txn_type == "Transfers":
            if "transfer" not in cat_value.lower():
                cat_value = "TRANSFER_OUT" if parsed_amount < 0 else "TRANSFER_IN"

        self.transaction_repository.update_transaction_by_id(
            self.editing_transaction_id,
            normalized_date,
            merchant,
            parsed_amount,
            cat_value,
        )

        self.handle_cancel_edit()
        self.item_list.selected_values.clear()
        self.search_text = ""
        self.load_data()

    def handle_cancel_edit(self):
        """Close the inline edit panel and clear edit state."""
        self.editing_transaction_id = None
        self.edit_widgets = None
        self.save_edit_btn_bounds = None
        self.cancel_edit_btn_bounds = None
        self.edit_status_message = ""
        self.edit_status_is_error = False

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        # Custom logging logic: Handling click in CategoryEditor
        # Handle open inline edit dropdowns first so clicks on options don't leak
        if self.editing_transaction_id and self.edit_widgets:
            for dd_key in ("txn_type", "category"):
                dd = self.edit_widgets[dd_key]
                if dd.is_open:
                    dd.handle_click(x, y)
                    self._unfocus_edit_textboxes()
                    self.search_bar_focused = False
                    return None

            if self.save_edit_btn_bounds:
                x1, y1, x2, y2 = self.save_edit_btn_bounds
                if x1 <= x <= x2 and y1 <= y <= y2:
                    self.handle_save_edit()
                    return None

            if self.cancel_edit_btn_bounds:
                x1, y1, x2, y2 = self.cancel_edit_btn_bounds
                if x1 <= x <= x2 and y1 <= y <= y2:
                    self.handle_cancel_edit()
                    return None

            edit_clicked = False
            for dd_key in ("txn_type", "category"):
                if self.edit_widgets[dd_key].handle_click(x, y):
                    edit_clicked = True
            tb_keys = ["date", "merchant", "amount"]
            if self.edit_widgets["category"].get_selected_value() == "Other":
                tb_keys.append("custom_category")
            for tb_key in tb_keys:
                if self.edit_widgets[tb_key].handle_click(x, y):
                    edit_clicked = True
            if edit_clicked:
                self.search_bar_focused = False
                self.delete_confirm_pending = False
                return None

        # Check edit button click (Transaction mode)
        if self.edit_btn_bounds:
            x1, y1, x2, y2 = self.edit_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.handle_edit()
                return None

        # Check submit button click (Merchant mode)
        if self.submit_btn_bounds:
            x1, y1, x2, y2 = self.submit_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.handle_submit()
                return None

        # Check toggle mode button click
        if self.toggle_mode_btn_bounds:
            x1, y1, x2, y2 = self.toggle_mode_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.handle_toggle_mode()
                return None

        # Check delete button click
        if self.delete_btn_bounds:
            x1, y1, x2, y2 = self.delete_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.handle_delete()
                return None

        # Clicking anywhere else cancels a pending delete confirmation
        self.delete_confirm_pending = False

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
                self.item_list.items_to_show += SelectableListConstants.ITEMS_PER_PAGE.value
                return None

        # Handle dropdown click (Merchant mode only)
        if self.show_merchants and self.category_dropdown:
            self.category_dropdown.handle_click(x, y)

        # Handle all selectable list clicks (item_list and any child class lists)
        if self.item_list:
            self.item_list.handle_click(x, y)


        return None

    def handle_submit(self):
        """Handle submit button click."""
        # Get selected category
        selected_category = self.category_dropdown.get_selected_value()
        if selected_category == "Other":
            selected_category = self.custom_category_text

        # Get selected items
        selected_items = self.item_list.get_selected_values()
        merchant_names = [item.split(" | ")[0].strip() for item in selected_items]
        if not merchant_names or not selected_category:
            return

        # Update category in database
        rows_updated = self.transaction_repository.update_category_by_item(
            merchant_names,
            selected_category
        )
        # Clear selections after submit
        self.item_list.selected_values.clear()
        self.search_text = ""
        self.load_data()


    def handle_toggle_mode(self):
        """Handle toggle mode button click - must be implemented in subclass."""
        self.handle_cancel_edit()
        self.delete_confirm_pending = False
        if self.show_merchants:
            self.show_merchants = False
            self.load_data()
        else:
            self.show_merchants = True
            self.load_data()

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        # Custom logging logic: Handling mouse movement in CategoryEditor
        if self.editing_transaction_id and self.edit_widgets:
            self.edit_widgets["txn_type"].handle_mouse_move(x, y)
            self.edit_widgets["category"].handle_mouse_move(x, y)

        # Handle dropdown hover (Merchant mode only)
        if self.show_merchants and self.category_dropdown:
            self.category_dropdown.handle_mouse_move(x, y)

        # Handle item list hover
        if self.item_list:
            self.item_list.handle_mouse_move(x, y)


    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        # Custom logging logic: Handling keyboard input in CategoryEditor
        if self.editing_transaction_id and self.edit_widgets:
            tb_keys = ["date", "merchant", "amount"]
            if self.edit_widgets["category"].get_selected_value() == "Other":
                tb_keys.append("custom_category")
            for tb_key in tb_keys:
                tb = self.edit_widgets[tb_key]
                if tb.is_focused:
                    tb.handle_key(key, action, mods)
                    return

        if action == GLFWConstants.PRESS or action == GLFWConstants.REPEAT:
            # Handle search bar input if focused
            if self.search_bar_focused:
                if key == GLFWConstants.KEY_BACKSPACE:
                    self.search_text = self.search_text[:-1]
                elif key == GLFWConstants.KEY_ENTER:
                    self.search_bar_focused = False
                elif 32 <= key <= 126:
                    char = chr(key)
                    if char.isalpha() and not (mods & glfw.MOD_SHIFT):
                        char = char.lower()
                    self.custom_category_text += char
                return

            # Handle custom category input if input box is visible (Merchant mode)
            if self.show_merchants and self.show_input_box:
                if key == GLFWConstants.KEY_BACKSPACE:
                    self.custom_category_text = self.custom_category_text[:-1]
                elif key == GLFWConstants.KEY_ENTER:
                    pass
                elif 32 <= key <= 126:
                    char = chr(key)
                    if char.isalpha() and not (mods & glfw.MOD_SHIFT):
                        char = char.lower()
                    self.custom_category_text += char


    def draw_more_btn(self, list_height):
        width = CategoryEditorConstants.MORE_BTN_WIDTH.value
        height = CategoryEditorConstants.MORE_BTN_HEIGHT.value
        text_size = CategoryEditorConstants.MORE_BTN_TEXT_SIZE.value

        # Draw More button if there are more items
        sorted_options = self.item_list.get_sorted_options()
        if len(sorted_options) > self.item_list.items_to_show:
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
                (130, 50, 30, 255)
            )

            self.more_btn_bounds = (more_btn_x, more_btn_y, more_btn_x + width, more_btn_y + height)
            self.start_y += height + CategoryEditorConstants.DROPDOWN_PADDING.value 
        else:
            self.more_btn_bounds = None
            self.start_y += CategoryEditorConstants.DROPDOWN_PADDING.value


    def get_content_height(self):
        """Calculate total content height for scrolling.

        Args:
            num_rows: Number of data rows
            row_height: Height of each row

        Returns:
            Total height of content
        """
        extra = (
            CategoryEditorConstants.EDIT_PANEL_HEIGHT.value
            if (not getattr(self, "show_merchants", True) and self.editing_transaction_id)
            else 0
        )
        return self.num_rows * self.row_height + extra

    def format_transaction_rows(self, data_df):
        """Format transaction dataframe rows for SelectableList display.

        Args:
            data_df: DataFrame of transactions

        Returns:
            List of formatted strings for display
        """
        # Custom logging logic: Formatting transaction rows for display
        formatted = []
        for _, row in data_df.iterrows():
            date_val = row[DBColumnNames.DATE.value]
            date_str = date_val.strftime('%m/%d/%Y') if hasattr(date_val, 'strftime') else 'N/A'
            item = row[DBColumnNames.item_NAME.value] if pd.notna(row[DBColumnNames.item_NAME.value]) else 'N/A'
            amount = abs(row[DBColumnNames.AMOUNT.value]) if pd.notna(row[DBColumnNames.AMOUNT.value]) else 0
            formatted.append(f"{date_str}  {item}  ${amount:,.2f}")
        return formatted

    def draw_load_more_button(self, has_more_rows, start_x_offset, btn_width, btn_height,
                               btn_text, btn_text_size, text_offset_y, text_thickness,
                               text_color, shadow_color, margin_top, margin_bottom):
        """Draw Load More button and return its bounds.

        Args:
            has_more_rows: Whether there are more rows to load
            start_x_offset: X offset from card edge
            btn_width: Button width
            btn_height: Button height
            btn_text: Button text
            btn_text_size: Font size for button text
            text_offset_y: Y offset for text within button
            text_thickness: Thickness for 3D text effect
            text_color: RGBA color for text
            shadow_color: RGBA color for shadow
            margin_top: Margin above button
            margin_bottom: Margin below button

        Returns:
            Tuple of (x, y, width, height) or None if not shown
        """
        if not has_more_rows:
            return None

        btn_x = ViewConstants.CARD_X.value + start_x_offset
        btn_y = self.start_y

        # Calculate text width for centering
        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, btn_text_size)
        text_width = calculate_text_width(btn_text, btn_text_size, font)
        text_x = btn_width / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            btn_width,
            btn_height,
            btn_text,
            text_width,
            font,
            text_x,
            text_offset_y,
            btn_text_size,
            text_thickness,
            text_color,
            shadow_color
        )

        self.start_y += btn_height + margin_bottom

        return (btn_x, btn_y, btn_width, btn_height)
  


    def draw_edit_categories_button(self, load_more_btn_bounds):
        """Draw Edit Categories button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + CategoryEditorConstants.ACTION_BTN_SPACING.value
            y = load_y
        else:
            # No load more button, position below section with margin
            self.start_y += CategoryEditorConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + CategoryEditorConstants.START_X_OFFSET.value
            y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, CategoryEditorConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(CategoryEditorConstants.EDIT_CATEGORIES_BTN_TEXT.value, CategoryEditorConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = CategoryEditorConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            CategoryEditorConstants.ACTION_BTN_WIDTH.value,
            CategoryEditorConstants.ACTION_BTN_HEIGHT.value,
            CategoryEditorConstants.EDIT_CATEGORIES_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            CategoryEditorConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            CategoryEditorConstants.ACTION_BTN_TEXT_SIZE.value,
            CategoryEditorConstants.ACTION_BTN_TEXT_THICKNESS.value,
            CategoryEditorConstants.ACTION_BTN_TEXT_COLOR.value,
            CategoryEditorConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        self.edit_categories_btn_bounds = (x, y, CategoryEditorConstants.ACTION_BTN_WIDTH.value, CategoryEditorConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += CategoryEditorConstants.ACTION_BTN_HEIGHT.value

    def load_data(self):
        pass

