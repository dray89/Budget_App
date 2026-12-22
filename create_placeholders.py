from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def create_placeholder_text_image(text: str, filename: str, width: int = 140, height: int = 30):
    """Create a simple placeholder text image.

    Args:
        text: Text to display
        filename: Output filename
        width: Image width
        height: Image height
    """
    # Create image with white background
    img = Image.new('RGBA', (width, height), (45, 55, 72, 255))
    draw = ImageDraw.Draw(img)

    # Try to use a default font
    try:
        font = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    # Calculate text position (centered)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (width - text_width) // 2
    y = (height - text_height) // 2

    # Draw text in white
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)

    # Save image
    output_path = Path("Assets") / filename
    img.save(output_path)
    print(f"Created {output_path}")


def create_placeholder_icon(filename: str, size: int = 64, color: tuple = (21, 101, 192, 255)):
    """Create a simple colored square placeholder icon.

    Args:
        filename: Output filename
        size: Icon size
        color: RGBA color tuple
    """
    # Create colored square
    img = Image.new('RGBA', (size, size), color)

    # Save image
    output_path = Path("Assets") / filename
    img.save(output_path)
    print(f"Created {output_path}")


def main():
    """Create all placeholder images."""
    assets_dir = Path("Assets")
    assets_dir.mkdir(exist_ok=True)

    # Sidebar text images for new menu items
    create_placeholder_text_image("Expenses", "expenses_sidebar_text.png")
    create_placeholder_text_image("Income", "income_sidebar_text.png")
    create_placeholder_text_image("Cash Flow", "cashflow_sidebar_text.png", width=140, height=30)
    create_placeholder_text_image("Settings", "settings_sidebar_text.png")

    # Dashboard/Plaid/Transactions (update menu.py to use these names)
    create_placeholder_text_image("Dashboard", "dashboard_sidebar_text.png")
    create_placeholder_text_image("Transactions", "transactions_sidebar_text.png")
    create_placeholder_text_image("Plaid", "plaid_sidebar_text.png")
    create_placeholder_text_image("Upload", "upload_sidebar_text.png")

    # App branding placeholders
    create_placeholder_text_image("Spend-aholic", "app_name_placeholder.png", width=300, height=50)
    create_placeholder_text_image("Track your spending", "welcome_subtitle_placeholder.png", width=280, height=30)

    # Icons
    create_placeholder_icon("expense_icon.png", size=48, color=(220, 53, 69, 255))  # Red
    create_placeholder_icon("income_icon.png", size=48, color=(34, 139, 34, 255))  # Green
    create_placeholder_icon("cashflow_icon.png", size=48, color=(21, 101, 192, 255))  # Blue
    create_placeholder_icon("settings_icon.png", size=48, color=(113, 128, 150, 255))  # Gray

    print("\nAll placeholder images created successfully!")


if __name__ == "__main__":
    main()
