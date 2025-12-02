from enum import Enum
from helpers import draw_rect, draw_texture, calculate_text_width
from render_text import TextRenderer
from view_constants import ViewConstants


class SelectableListConstants(Enum):
    """Selectable list configuration constants."""

    ITEM_HEIGHT = 30
    MAX_VISIBLE_ITEMS = 8
    ITEMS_PER_PAGE = 8
    PADDING = 10

    # Colors
    LIST_BG = (1, 1, 1, 1)
    LIST_BORDER = (0.7, 0.7, 0.7, 1)
    HOVER_BG = (0.9, 0.95, 1, 1)
    TEXT_COLOR = (45, 55, 72, 255)
    CHECKBOX_BORDER = (0.5, 0.5, 0.5, 1)
    CHECKBOX_CHECKED = (0.192, 0.494, 0.941, 1)
    CHECKBOX_BG = (1, 1, 1, 1)

    TEXT_SIZE = 13
    BORDER_WIDTH = 2
    CHECKBOX_SIZE = 16
    CHECKBOX_MARGIN = 8

    # More button
    MORE_BTN_HEIGHT = 30
    MORE_BTN_TEXT = "More"
    MORE_BTN_TEXT_SIZE = 13
    MORE_BTN_TEXT_COLOR = (21, 101, 192, 255)


class SelectableList:
    """Multi-select list component with checkboxes."""

    def __init__(self, x, y, width, options, background=None):
        """Initialize selectable list.

        Args:
            x: X position
            y: Y position
            width: Width of list
            options: List of option strings
            background: Background instance for texture cutout effect
        """
        self.x = x
        self.y = y
        self.width = width
        self.options = options
        self.selected_indices = set()
        self.hover_index = -1
        self.text_renderer = TextRenderer()
        self.background = background
        self.items_to_show = SelectableListConstants.ITEMS_PER_PAGE.value
        self.more_btn_bounds = None

        # Calculate height based on visible items
        visible_items = min(len(options), self.items_to_show)
        self.height = visible_items * SelectableListConstants.ITEM_HEIGHT.value

        # Add height for More button if needed
        if len(options) > self.items_to_show:
            self.height += SelectableListConstants.MORE_BTN_HEIGHT.value

    def draw(self):
        """Draw the selectable list."""
        visible_items = min(len(self.options), self.items_to_show)
        list_height = visible_items * SelectableListConstants.ITEM_HEIGHT.value

        # Draw list background
        draw_rect(
            self.x,
            self.y,
            self.width,
            list_height,
            SelectableListConstants.LIST_BG.value
        )

        # Draw each option
        for i, option in enumerate(self.options[:visible_items]):
            item_y = self.y + (i * SelectableListConstants.ITEM_HEIGHT.value)

            # Calculate text width for hover background
            font_type = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, SelectableListConstants.TEXT_SIZE.value)
            text_width = calculate_text_width(option, SelectableListConstants.TEXT_SIZE.value, font_type)

            checkbox_x = self.x + SelectableListConstants.CHECKBOX_MARGIN.value
            text_x = checkbox_x + SelectableListConstants.CHECKBOX_SIZE.value + SelectableListConstants.CHECKBOX_MARGIN.value

            # Calculate hover background width based on text
            hover_width = (text_x - self.x) + text_width + SelectableListConstants.CHECKBOX_MARGIN.value

            # Draw hover background
            if i == self.hover_index:
                draw_rect(
                    self.x,
                    item_y,
                    hover_width,
                    SelectableListConstants.ITEM_HEIGHT.value,
                    SelectableListConstants.HOVER_BG.value
                )

            # Draw checkbox
            checkbox_y = item_y + (SelectableListConstants.ITEM_HEIGHT.value - SelectableListConstants.CHECKBOX_SIZE.value) // 2
            self._draw_checkbox(checkbox_x, checkbox_y, i in self.selected_indices)

            # Draw option text (centered vertically with checkbox)
            text_y = item_y + (SelectableListConstants.ITEM_HEIGHT.value - SelectableListConstants.TEXT_SIZE.value) // 2
            self.text_renderer.draw_text_over_image(
                option,
                text_x,
                text_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                SelectableListConstants.TEXT_COLOR.value
            )

        # Draw More button if there are more items
        if len(self.options) > self.items_to_show:
            more_btn_y = self.y + list_height
            more_btn_text = SelectableListConstants.MORE_BTN_TEXT.value

            # Draw More button background
            draw_rect(
                self.x,
                more_btn_y,
                self.width,
                SelectableListConstants.MORE_BTN_HEIGHT.value,
                SelectableListConstants.LIST_BG.value
            )

            # Draw More button text
            self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, SelectableListConstants.MORE_BTN_TEXT_SIZE.value)
            text_y = more_btn_y + (SelectableListConstants.MORE_BTN_HEIGHT.value - SelectableListConstants.MORE_BTN_TEXT_SIZE.value) // 2
            self.text_renderer.draw_text_over_image(
                more_btn_text,
                self.x + SelectableListConstants.CHECKBOX_MARGIN.value,
                text_y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                SelectableListConstants.MORE_BTN_TEXT_COLOR.value
            )

            # Store button bounds for click detection
            self.more_btn_bounds = (
                self.x,
                more_btn_y,
                self.x + self.width,
                more_btn_y + SelectableListConstants.MORE_BTN_HEIGHT.value
            )
        else:
            self.more_btn_bounds = None

    def _draw_border(self, x, y, width, height):
        """Draw border around rectangle."""
        border_width = SelectableListConstants.BORDER_WIDTH.value
        border_color = SelectableListConstants.LIST_BORDER.value

        # Top
        draw_rect(x, y, width, border_width, border_color)
        # Bottom
        draw_rect(x, y + height - border_width, width, border_width, border_color)
        # Left
        draw_rect(x, y, border_width, height, border_color)
        # Right
        draw_rect(x + width - border_width, y, border_width, height, border_color)

    def _draw_checkbox(self, x, y, is_checked):
        """Draw a checkbox.

        Args:
            x: X position
            y: Y position
            is_checked: Whether the checkbox is checked
        """
        checkbox_size = SelectableListConstants.CHECKBOX_SIZE.value

        # Fill with background texture if checked, otherwise white
        if is_checked and self.background:
            draw_texture(
                self.background.texture_id,
                x,
                y,
                checkbox_size,
                checkbox_size
            )
        else:
            draw_rect(
                x,
                y,
                checkbox_size,
                checkbox_size,
                SelectableListConstants.CHECKBOX_BG.value
            )

        # Draw checkbox border
        border_width = SelectableListConstants.BORDER_WIDTH.value
        border_color = SelectableListConstants.CHECKBOX_BORDER.value

        # Top
        draw_rect(x, y, checkbox_size, border_width, border_color)
        # Bottom
        draw_rect(x, y + checkbox_size - border_width, checkbox_size, border_width, border_color)
        # Left
        draw_rect(x, y, border_width, checkbox_size, border_color)
        # Right
        draw_rect(x + checkbox_size - border_width, y, border_width, checkbox_size, border_color)

    def handle_click(self, x, y):
        """Handle click on list.

        Args:
            x: Click x position
            y: Click y position

        Returns:
            True if selection changed, False otherwise
        """
        # Check More button first
        if self.more_btn_bounds:
            x1, y1, x2, y2 = self.more_btn_bounds
            if x1 <= x <= x2 and y1 <= y <= y2:
                # Load more items
                self.items_to_show += SelectableListConstants.ITEMS_PER_PAGE.value
                # Recalculate height
                visible_items = min(len(self.options), self.items_to_show)
                self.height = visible_items * SelectableListConstants.ITEM_HEIGHT.value
                # Add height for More button if still needed
                if len(self.options) > self.items_to_show:
                    self.height += SelectableListConstants.MORE_BTN_HEIGHT.value
                return True

        visible_items = min(len(self.options), self.items_to_show)
        list_height = visible_items * SelectableListConstants.ITEM_HEIGHT.value

        if (self.x <= x <= self.x + self.width and
            self.y <= y <= self.y + list_height):
            # Calculate which item was clicked
            item_index = int((y - self.y) / SelectableListConstants.ITEM_HEIGHT.value)
            if 0 <= item_index < visible_items:
                # Toggle selection
                if item_index in self.selected_indices:
                    self.selected_indices.remove(item_index)
                else:
                    self.selected_indices.add(item_index)
                return True

        return False

    def handle_mouse_move(self, x, y):
        """Handle mouse movement over list.

        Args:
            x: Mouse x position
            y: Mouse y position
        """
        visible_items = min(len(self.options), self.items_to_show)
        list_height = visible_items * SelectableListConstants.ITEM_HEIGHT.value

        if (self.x <= x <= self.x + self.width and
            self.y <= y <= self.y + list_height):
            # Calculate which item is being hovered
            item_index = int((y - self.y) / SelectableListConstants.ITEM_HEIGHT.value)
            if 0 <= item_index < visible_items:
                self.hover_index = item_index
            else:
                self.hover_index = -1
        else:
            self.hover_index = -1

    def get_selected_values(self):
        """Get the currently selected option values.

        Returns:
            List of selected option strings
        """
        return [self.options[i] for i in sorted(self.selected_indices)]
