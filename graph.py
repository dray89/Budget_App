"""General graph generation for data visualization."""
from enum import Enum
from typing import List, Tuple, Optional, Dict, Any
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import gl_wrapper as gl


class GraphConstants(Enum):
    """Graph configuration constants."""

    DEFAULT_DPI = 100
    DEFAULT_WIDTH = 640
    DEFAULT_HEIGHT = 400
    DEFAULT_LINE_WIDTH = 2
    DEFAULT_ALPHA = 0.3


class Graph:
    """General purpose graph generator for creating various chart types."""

    def __init__(self, width: int = None, height: int = None, dpi: int = None):
        """Initialize graph generator.

        Args:
            width: Graph width in pixels
            height: Graph height in pixels
            dpi: Dots per inch for rendering
        """
        self.width = width or GraphConstants.DEFAULT_WIDTH.value
        self.height = height or GraphConstants.DEFAULT_HEIGHT.value
        self.dpi = dpi or GraphConstants.DEFAULT_DPI.value
        self.texture = None
        self.texture_width = 0
        self.texture_height = 0

    def create_line_graph(self, x_data: List, y_data: List,
                         xlabel: str = '', ylabel: str = '',
                         line_color: Tuple[float, float, float] = None,
                         line_width: float = None,
                         grid: bool = True) -> int:
        """Create a line graph.

        Args:
            x_data: X-axis data points
            y_data: Y-axis data points
            xlabel: Label for X-axis
            ylabel: Label for Y-axis
            line_color: RGB tuple (0-1 range) for line color
            line_width: Width of the line
            grid: Whether to show grid

        Returns:
            OpenGL texture ID
        """
        # Custom logging logic: Creating line graph
        line_color = line_color or (0.082, 0.396, 0.753)
        line_width = line_width or GraphConstants.DEFAULT_LINE_WIDTH.value

        fig, ax = plt.subplots(figsize=(self.width / self.dpi, self.height / self.dpi), dpi=self.dpi)

        ax.plot(x_data, y_data, color=line_color, linewidth=line_width)

        if xlabel:
            ax.set_xlabel(xlabel, fontsize=12)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=12)

        if grid:
            ax.grid(True, alpha=GraphConstants.DEFAULT_ALPHA.value)

        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()

        return self._convert_to_texture(fig)

    def create_bar_graph(self, x_labels: List[str], y_data: List[float],
                        xlabel: str = '', ylabel: str = '',
                        bar_color: Tuple[float, float, float] = None,
                        grid: bool = True) -> int:
        """Create a bar graph.

        Args:
            x_labels: Labels for X-axis categories
            y_data: Heights of bars
            xlabel: Label for X-axis
            ylabel: Label for Y-axis
            bar_color: RGB tuple (0-1 range) for bar color
            grid: Whether to show grid

        Returns:
            OpenGL texture ID
        """
        # Custom logging logic: Creating bar graph
        bar_color = bar_color or (0.082, 0.396, 0.753)

        fig, ax = plt.subplots(figsize=(self.width / self.dpi, self.height / self.dpi), dpi=self.dpi)

        ax.bar(x_labels, y_data, color=bar_color)

        if xlabel:
            ax.set_xlabel(xlabel, fontsize=12)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=12)

        if grid:
            ax.grid(True, alpha=GraphConstants.DEFAULT_ALPHA.value, axis='y')

        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()

        return self._convert_to_texture(fig)

    def create_pie_chart(self, labels: List[str], sizes: List[float],
                        colors: Optional[List[Tuple[float, float, float]]] = None,
                        autopct: str = '%1.1f%%') -> int:
        """Create a pie chart.

        Args:
            labels: Labels for each slice
            sizes: Sizes of each slice
            colors: Optional list of RGB tuples for slice colors
            autopct: Format string for percentage labels

        Returns:
            OpenGL texture ID
        """
        # Custom logging logic: Creating pie chart
        fig, ax = plt.subplots(figsize=(self.width / self.dpi, self.height / self.dpi), dpi=self.dpi)

        ax.pie(sizes, labels=labels, colors=colors, autopct=autopct, startangle=90)
        ax.axis('equal')

        plt.tight_layout()

        return self._convert_to_texture(fig)

    def create_multi_line_graph(self, x_data: List, y_data_list: List[List[float]],
                               labels: List[str],
                               xlabel: str = '', ylabel: str = '',
                               colors: Optional[List[Tuple[float, float, float]]] = None,
                               line_width: float = None,
                               grid: bool = True) -> int:
        """Create a graph with multiple lines.

        Args:
            x_data: X-axis data points (shared across all lines)
            y_data_list: List of Y-axis data for each line
            labels: Labels for each line (for legend)
            xlabel: Label for X-axis
            ylabel: Label for Y-axis
            colors: Optional list of RGB tuples for line colors
            line_width: Width of lines
            grid: Whether to show grid

        Returns:
            OpenGL texture ID
        """
        # Custom logging logic: Creating multi-line graph
        line_width = line_width or GraphConstants.DEFAULT_LINE_WIDTH.value

        fig, ax = plt.subplots(figsize=(self.width / self.dpi, self.height / self.dpi), dpi=self.dpi)

        for idx, y_data in enumerate(y_data_list):
            color = colors[idx] if colors and idx < len(colors) else None
            label = labels[idx] if idx < len(labels) else f'Line {idx+1}'
            ax.plot(x_data, y_data, color=color, linewidth=line_width, label=label)

        if xlabel:
            ax.set_xlabel(xlabel, fontsize=12)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=12)

        if grid:
            ax.grid(True, alpha=GraphConstants.DEFAULT_ALPHA.value)

        ax.legend()
        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()

        return self._convert_to_texture(fig)

    def create_scatter_plot(self, x_data: List[float], y_data: List[float],
                           xlabel: str = '', ylabel: str = '',
                           marker_color: Tuple[float, float, float] = None,
                           marker_size: float = 50,
                           grid: bool = True) -> int:
        """Create a scatter plot.

        Args:
            x_data: X-axis data points
            y_data: Y-axis data points
            xlabel: Label for X-axis
            ylabel: Label for Y-axis
            marker_color: RGB tuple (0-1 range) for marker color
            marker_size: Size of markers
            grid: Whether to show grid

        Returns:
            OpenGL texture ID
        """
        # Custom logging logic: Creating scatter plot
        marker_color = marker_color or (0.082, 0.396, 0.753)

        fig, ax = plt.subplots(figsize=(self.width / self.dpi, self.height / self.dpi), dpi=self.dpi)

        ax.scatter(x_data, y_data, color=marker_color, s=marker_size)

        if xlabel:
            ax.set_xlabel(xlabel, fontsize=12)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=12)

        if grid:
            ax.grid(True, alpha=GraphConstants.DEFAULT_ALPHA.value)

        plt.tight_layout()

        return self._convert_to_texture(fig)

    def _convert_to_texture(self, fig) -> int:
        """Convert matplotlib figure to OpenGL texture.

        Args:
            fig: Matplotlib figure object

        Returns:
            OpenGL texture ID
        """
        # Custom logging logic: Converting figure to texture
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=self.dpi, bbox_inches='tight', facecolor='white')
        buf.seek(0)
        img = Image.open(buf)
        plt.close(fig)

        # Flip image vertically for OpenGL texture coordinates
        img = img.transpose(Image.FLIP_TOP_BOTTOM)

        img_data = np.array(img)
        self.texture = gl.load_texture_from_array(img_data)
        self.texture_width = img.width
        self.texture_height = img.height

        return self.texture

    def get_texture_dimensions(self) -> Tuple[int, int]:
        """Get dimensions of the last generated texture.

        Returns:
            Tuple of (width, height)
        """
        return (self.texture_width, self.texture_height)
