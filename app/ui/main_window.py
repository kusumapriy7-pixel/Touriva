"""
main_window.py - The outer shell of the TravelMate AI desktop application.

This file creates:
- The main application window (title bar, size, background)
- The sidebar navigation on the left
- The content area on the right that swaps pages in and out

Think of this as the picture frame. The actual paintings (dashboard,
trip planner, etc.) go inside the frame but are defined in separate files.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor, QPalette, QIcon


# ── Colour palette ─────────────────────────────────────────────────────────
# Define every colour in one place so changing the theme later is easy.
COLOURS = {
    "sidebar_bg":      "#1a1f36",   # Dark navy – sidebar background
    "sidebar_hover":   "#2d3561",   # Slightly lighter navy – button hover
    "sidebar_active":  "#4361ee",   # Bright blue – currently selected page
    "accent":          "#4361ee",   # Primary accent blue
    "accent_light":    "#7b9cff",   # Lighter blue for sub-text
    "content_bg":      "#f0f4ff",   # Very light blue-grey – content background
    "card_bg":         "#ffffff",   # White – card backgrounds
    "text_primary":    "#1a1f36",   # Dark navy – main text
    "text_secondary":  "#6b7280",   # Medium grey – secondary text
    "text_sidebar":    "#c8d0f0",   # Light blue-grey – sidebar text
    "success":         "#10b981",   # Green
    "warning":         "#f59e0b",   # Amber
    "danger":          "#ef4444",   # Red
    "border":          "#e5e7eb",   # Light grey – card borders
}


class SidebarButton(QPushButton):
    """
    A custom navigation button for the sidebar.

    Regular QPushButton doesn't look like a sidebar nav item, so we
    subclass it and apply specific styling. Each button holds an emoji
    icon and a text label, and changes colour when selected.
    """

    def __init__(self, icon: str, label: str, parent=None):
        super().__init__(parent)

        # Display both the emoji icon and the text label
        self.setText(f"  {icon}   {label}")
        self.setFixedHeight(50)
        self.setCheckable(True)          # Lets us toggle it on/off
        self.setCursor(Qt.PointingHandCursor)

        font = QFont("Segoe UI", 10)
        self.setFont(font)

        # Base style (not selected / not hovered)
        self._update_style(selected=False)

    def _update_style(self, selected: bool):
        if selected:
            bg     = COLOURS["sidebar_active"]
            fg     = "#ffffff"
            border = f"border-left: 4px solid #ffffff;"
        else:
            bg     = "transparent"
            fg     = COLOURS["text_sidebar"]
            border = "border-left: 4px solid transparent;"

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {fg};
                border: none;
                {border}
                text-align: left;
                padding: 0px 20px;
                border-radius: 0px;
            }}
            QPushButton:hover {{
                background-color: {COLOURS["sidebar_hover"]};
                color: #ffffff;
            }}
        """)

    # Called externally to mark this button as the active page
    def set_active(self, active: bool):
        self._update_style(selected=active)


class Sidebar(QFrame):
    """
    The left-hand navigation panel.

    Contains:
    - App logo and name at the top
    - Navigation buttons in the middle
    - Version info at the bottom
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(240)
        self.setStyleSheet(f"background-color: {COLOURS['sidebar_bg']}; border: none;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Logo / branding area ──────────────────────────────────────
        logo_area = QWidget()
        logo_area.setFixedHeight(90)
        logo_area.setStyleSheet(f"""
            background-color: {COLOURS['sidebar_active']};
            border-bottom: 2px solid #2d3561;
        """)
        logo_layout = QVBoxLayout(logo_area)
        logo_layout.setContentsMargins(20, 15, 20, 15)
        logo_layout.setSpacing(2)

        app_name = QLabel("✈  TravelMate AI")
        app_name.setFont(QFont("Segoe UI", 13, QFont.Bold))
        app_name.setStyleSheet("color: #ffffff;")

        tagline = QLabel("Intelligent Travel Planning")
        tagline.setFont(QFont("Segoe UI", 8))
        tagline.setStyleSheet("color: rgba(255,255,255,0.75);")

        logo_layout.addWidget(app_name)
        logo_layout.addWidget(tagline)
        layout.addWidget(logo_area)

        # ── Spacer before nav ─────────────────────────────────────────
        layout.addSpacing(10)

        # ── Navigation section label ──────────────────────────────────
        nav_label = QLabel("  NAVIGATION")
        nav_label.setFont(QFont("Segoe UI", 7, QFont.Bold))
        nav_label.setStyleSheet(f"color: {COLOURS['accent_light']}; padding: 10px 20px 5px 20px;")
        layout.addWidget(nav_label)

        # ── Navigation buttons ────────────────────────────────────────
        # Each tuple: (emoji, label text, page index in QStackedWidget)
        self.nav_items = [
            ("🏠", "Dashboard",         0),
            ("🗺️",  "Plan a Trip",       1),
            ("📋", "Itinerary",          2),
            ("💾", "Saved Trips",        3),
            ("💰", "Budget Overview",    4),
            ("🔍", "Explore",            5),
            ("⚙️",  "Settings",          6),
        ]

        self.buttons: list[SidebarButton] = []

        for icon, label, _ in self.nav_items:
            btn = SidebarButton(icon, label)
            layout.addWidget(btn)
            self.buttons.append(btn)

        # ── Push remaining items to the bottom ────────────────────────
        layout.addStretch()

        # ── Bottom section ────────────────────────────────────────────
        bottom_separator = QFrame()
        bottom_separator.setFrameShape(QFrame.HLine)
        bottom_separator.setStyleSheet(f"color: {COLOURS['sidebar_hover']};")
        layout.addWidget(bottom_separator)

        version_label = QLabel("  v1.0.0  –  TravelMate AI")
        version_label.setFont(QFont("Segoe UI", 7))
        version_label.setStyleSheet(f"color: {COLOURS['accent_light']}; padding: 10px;")
        layout.addWidget(version_label)

    def set_active_index(self, index: int):
        """Highlight the button at position `index`, un-highlight all others."""
        for i, btn in enumerate(self.buttons):
            btn.set_active(i == index)


class PlaceholderPage(QWidget):
    """
    A temporary placeholder shown for pages that haven't been built yet.
    It shows the page name and a friendly message so the app still runs
    without errors during development.
    """

    def __init__(self, title: str, description: str, emoji: str = "🚧"):
        super().__init__()
        self.setStyleSheet(f"background-color: {COLOURS['content_bg']};")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(15)

        # Big emoji
        icon_label = QLabel(emoji)
        icon_label.setFont(QFont("Segoe UI", 48))
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)

        # Page title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title_label.setStyleSheet(f"color: {COLOURS['text_primary']};")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel(description)
        desc_label.setFont(QFont("Segoe UI", 11))
        desc_label.setStyleSheet(f"color: {COLOURS['text_secondary']};")
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        # Coming soon badge
        badge = QLabel("  Coming in the next development stage  ")
        badge.setFont(QFont("Segoe UI", 9))
        badge.setStyleSheet(f"""
            background-color: {COLOURS['accent']};
            color: white;
            border-radius: 12px;
            padding: 6px 16px;
        """)
        badge.setAlignment(Qt.AlignCenter)
        badge.setFixedHeight(32)
        layout.addWidget(badge, alignment=Qt.AlignCenter)


class MainWindow(QMainWindow):
    """
    The top-level application window.

    This is the first thing created when the app starts. It:
    1. Sets the window title, size, and minimum size.
    2. Creates the sidebar on the left.
    3. Creates a QStackedWidget on the right that holds all pages.
    4. Connects each sidebar button to show the matching page.
    """

    def __init__(self):
        super().__init__()

        # ── Window properties ─────────────────────────────────────────
        self.setWindowTitle("TravelMate AI – Intelligent Travel Planning Assistant")
        self.resize(1200, 750)
        self.setMinimumSize(900, 600)

        # Apply background colour to the window itself
        self.setStyleSheet(f"background-color: {COLOURS['content_bg']};")

        # ── Root layout ───────────────────────────────────────────────
        # The root widget holds the sidebar and content area side by side.
        root_widget = QWidget()
        root_layout = QHBoxLayout(root_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.setCentralWidget(root_widget)

        # ── Sidebar ───────────────────────────────────────────────────
        self.sidebar = Sidebar()
        root_layout.addWidget(self.sidebar)

        # ── Page stack ───────────────────────────────────────────────
        # QStackedWidget is like a stack of cards — only one is visible at a time.
        self.page_stack = QStackedWidget()
        self.page_stack.setStyleSheet(f"background-color: {COLOURS['content_bg']};")
        root_layout.addWidget(self.page_stack)

        # ── Create pages ──────────────────────────────────────────────
        # Day 1: We import the real Dashboard. All others are placeholders.
        # In later stages, we replace each placeholder with a real page.
        self._build_pages()

        # ── Connect sidebar buttons ───────────────────────────────────
        for i, btn in enumerate(self.sidebar.buttons):
            # Using a default-argument trick to capture the loop variable `i`
            btn.clicked.connect(lambda checked, idx=i: self._navigate(idx))

        # ── Start on the dashboard (index 0) ─────────────────────────
        self._navigate(0)

    def _build_pages(self):
        """
        Add one widget per navigation item to the page stack.
        The order must match the order of nav_items in Sidebar.
        """
        # Import the real Dashboard (built below in this stage)
        from app.ui.dashboard import DashboardPage

        pages = [
            DashboardPage(),
            PlaceholderPage(
                "Plan a Trip",
                "Fill in your destination, dates, budget and interests\n"
                "to generate a personalised AI itinerary.",
                "🗺️"
            ),
            PlaceholderPage(
                "Itinerary",
                "Your AI-generated day-by-day travel plan\n"
                "will appear here after you create a trip.",
                "📋"
            ),
            PlaceholderPage(
                "Saved Trips",
                "All your saved trips are stored locally.\n"
                "Open, edit or delete them any time.",
                "💾"
            ),
            PlaceholderPage(
                "Budget Overview",
                "See a detailed breakdown of your estimated travel costs\n"
                "and compare them against your budget.",
                "💰"
            ),
            PlaceholderPage(
                "Explore Destinations",
                "Discover popular destinations, attractions,\n"
                "restaurants and hidden gems.",
                "🔍"
            ),
            PlaceholderPage(
                "Settings",
                "Configure your API keys, default currency\n"
                "and other application preferences.",
                "⚙️"
            ),
        ]

        for page in pages:
            self.page_stack.addWidget(page)

    def _navigate(self, index: int):
        """Switch the visible page and update the sidebar highlight."""
        self.page_stack.setCurrentIndex(index)
        self.sidebar.set_active_index(index)
