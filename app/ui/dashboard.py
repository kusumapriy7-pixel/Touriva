"""
dashboard.py - The home screen of TravelMate AI.

This is the first page the user sees when they open the application.
It shows:
- A welcome banner with the app name and tagline
- Quick-action cards to start common tasks
- A statistics row showing placeholder numbers
- A "recent trips" section (shows a message when no trips are saved yet)

Everything here is pure UI — no API calls, no database reads on this page yet.
Those come in later stages.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea, QGridLayout,
    QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor


# ── Shared colour palette (keep in sync with main_window.py) ───────────────
COLOURS = {
    "content_bg":    "#f0f4ff",
    "card_bg":       "#ffffff",
    "accent":        "#4361ee",
    "accent_light":  "#7b9cff",
    "text_primary":  "#1a1f36",
    "text_secondary":"#6b7280",
    "success":       "#10b981",
    "warning":       "#f59e0b",
    "danger":        "#ef4444",
    "border":        "#e5e7eb",
    "gradient_start":"#4361ee",
    "gradient_end":  "#7b2d8b",
}


def make_card(parent=None) -> QFrame:
    """
    Returns a white rounded card widget.
    Used as a building block for every card on this page.
    """
    card = QFrame(parent)
    card.setStyleSheet(f"""
        QFrame {{
            background-color: {COLOURS['card_bg']};
            border: 1px solid {COLOURS['border']};
            border-radius: 12px;
        }}
    """)
    return card


class StatCard(QFrame):
    """
    A small card that displays a single statistic.
    Example: "0  Trips Planned"

    Parameters
    ----------
    value   : The big number or text shown prominently.
    label   : A short description shown underneath.
    emoji   : An emoji displayed at the top of the card.
    colour  : The colour used for the value text.
    """

    def __init__(self, value: str, label: str, emoji: str, colour: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOURS['card_bg']};
                border: 1px solid {COLOURS['border']};
                border-radius: 12px;
            }}
        """)
        self.setMinimumHeight(110)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignCenter)

        emoji_lbl = QLabel(emoji)
        emoji_lbl.setFont(QFont("Segoe UI", 22))
        emoji_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(emoji_lbl)

        value_lbl = QLabel(value)
        value_lbl.setFont(QFont("Segoe UI", 20, QFont.Bold))
        value_lbl.setStyleSheet(f"color: {colour}; border: none;")
        value_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_lbl)

        label_lbl = QLabel(label)
        label_lbl.setFont(QFont("Segoe UI", 9))
        label_lbl.setStyleSheet(f"color: {COLOURS['text_secondary']}; border: none;")
        label_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(label_lbl)


class QuickActionCard(QFrame):
    """
    A larger card with an emoji icon, a title, a description and a button.
    Clicking the button emits the `action_clicked` signal with an integer
    index that tells MainWindow which page to navigate to.
    """

    action_clicked = Signal(int)   # emits the page index to navigate to

    def __init__(
        self,
        emoji: str,
        title: str,
        description: str,
        button_text: str,
        page_index: int,
        accent_colour: str,
        parent=None,
    ):
        super().__init__(parent)
        self._page_index = page_index

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOURS['card_bg']};
                border: 1px solid {COLOURS['border']};
                border-radius: 14px;
            }}
        """)
        self.setMinimumHeight(200)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(10)

        # Emoji icon
        icon_lbl = QLabel(emoji)
        icon_lbl.setFont(QFont("Segoe UI", 32))
        layout.addWidget(icon_lbl)

        # Title
        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))
        title_lbl.setStyleSheet(f"color: {COLOURS['text_primary']}; border: none;")
        layout.addWidget(title_lbl)

        # Description
        desc_lbl = QLabel(description)
        desc_lbl.setFont(QFont("Segoe UI", 9))
        desc_lbl.setStyleSheet(f"color: {COLOURS['text_secondary']}; border: none;")
        desc_lbl.setWordWrap(True)
        layout.addWidget(desc_lbl)

        layout.addStretch()

        # Action button
        btn = QPushButton(button_text)
        btn.setFixedHeight(38)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFont(QFont("Segoe UI", 9, QFont.Bold))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {accent_colour};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 0px 16px;
            }}
            QPushButton:hover {{
                background-color: {COLOURS['accent_light']};
            }}
            QPushButton:pressed {{
                background-color: {COLOURS['accent']};
            }}
        """)
        btn.clicked.connect(lambda: self.action_clicked.emit(self._page_index))
        layout.addWidget(btn)


class DashboardPage(QWidget):
    """
    The main dashboard / home screen.

    Layout (top to bottom):
    ┌─────────────────────────────────────────────────┐
    │ Welcome banner                                  │
    ├─────────────────────────────────────────────────┤
    │ Stat cards row  (trips planned / saved / etc.)  │
    ├─────────────────────────────────────────────────┤
    │ Quick actions   (3 cards side by side)          │
    ├─────────────────────────────────────────────────┤
    │ Recent trips section                            │
    └─────────────────────────────────────────────────┘
    """

    # Emitted when the user clicks a quick-action button.
    # MainWindow listens to this to navigate pages.
    navigate_to = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color: {COLOURS['content_bg']};")

        # Wrap everything in a scroll area so it works on small screens
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: transparent; border: none;")
        outer_layout.addWidget(scroll)

        # Inner container that holds all the actual content
        content = QWidget()
        content.setStyleSheet(f"background-color: {COLOURS['content_bg']};")
        scroll.setWidget(content)

        self.main_layout = QVBoxLayout(content)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(24)

        self._build_welcome_banner()
        self._build_stats_row()
        self._build_quick_actions()
        self._build_recent_trips()

        self.main_layout.addStretch()

    # ── Section builders ───────────────────────────────────────────────────

    def _build_welcome_banner(self):
        """
        A colourful gradient banner at the top of the dashboard.
        Shows the app name, a tagline and a 'Start Planning' button.
        """
        banner = QFrame()
        banner.setMinimumHeight(140)
        banner.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLOURS['gradient_start']},
                    stop:1 {COLOURS['gradient_end']}
                );
                border-radius: 16px;
                border: none;
            }}
        """)

        layout = QHBoxLayout(banner)
        layout.setContentsMargins(32, 24, 32, 24)

        # Left side: text
        text_col = QVBoxLayout()
        text_col.setSpacing(6)

        greeting = QLabel("Welcome to TravelMate AI ✈️")
        greeting.setFont(QFont("Segoe UI", 18, QFont.Bold))
        greeting.setStyleSheet("color: white; border: none;")
        text_col.addWidget(greeting)

        sub = QLabel(
            "Plan your perfect trip with AI-powered itineraries, "
            "budget tracking and destination guides."
        )
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color: rgba(255,255,255,0.85); border: none;")
        sub.setWordWrap(True)
        text_col.addWidget(sub)

        layout.addLayout(text_col, stretch=3)

        # Right side: big action button
        start_btn = QPushButton("✈  Start Planning")
        start_btn.setFixedSize(170, 44)
        start_btn.setCursor(Qt.PointingHandCursor)
        start_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #4361ee;
                border: none;
                border-radius: 10px;
                padding: 0px 20px;
            }
            QPushButton:hover {
                background-color: #f0f4ff;
            }
        """)
        # Navigate to Trip Planner page (index 1)
        start_btn.clicked.connect(lambda: self.navigate_to.emit(1))
        layout.addWidget(start_btn, alignment=Qt.AlignRight | Qt.AlignVCenter)

        self.main_layout.addWidget(banner)

    def _build_stats_row(self):
        """Four small stat cards showing high-level numbers."""
        row_layout = QHBoxLayout()
        row_layout.setSpacing(16)

        stats = [
            ("0",   "Trips Planned",   "🗺️",  COLOURS["accent"]),
            ("0",   "Trips Saved",     "💾",  COLOURS["success"]),
            ("$0",  "Total Budgeted",  "💰",  COLOURS["warning"]),
            ("0",   "Days Planned",    "📅",  COLOURS["gradient_end"]),
        ]

        for value, label, emoji, colour in stats:
            card = StatCard(value, label, emoji, colour)
            row_layout.addWidget(card)

        self.main_layout.addLayout(row_layout)

    def _build_quick_actions(self):
        """Section header + three quick-action cards."""
        # Section header
        header = QLabel("Quick Actions")
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet(f"color: {COLOURS['text_primary']}; border: none;")
        self.main_layout.addWidget(header)

        # Cards row
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        actions = [
            {
                "emoji":        "🗺️",
                "title":        "Plan a New Trip",
                "description":  "Enter your destination, travel dates, budget "
                                "and interests to generate a personalised "
                                "AI itinerary.",
                "button":       "→  Open Trip Planner",
                "page":         1,
                "colour":       COLOURS["accent"],
            },
            {
                "emoji":        "🔍",
                "title":        "Explore Destinations",
                "description":  "Discover popular destinations, famous "
                                "attractions, restaurants and local gems "
                                "around the world.",
                "button":       "→  Explore Now",
                "page":         5,
                "colour":       "#7b2d8b",
            },
            {
                "emoji":        "💾",
                "title":        "View Saved Trips",
                "description":  "Open and manage your previously saved trips. "
                                "Edit details, export to PDF or delete old plans.",
                "button":       "→  View Saved Trips",
                "page":         3,
                "colour":       COLOURS["success"],
            },
        ]

        for action in actions:
            card = QuickActionCard(
                emoji        = action["emoji"],
                title        = action["title"],
                description  = action["description"],
                button_text  = action["button"],
                page_index   = action["page"],
                accent_colour= action["colour"],
            )
            # Forward the navigation signal up to MainWindow
            card.action_clicked.connect(self.navigate_to.emit)
            cards_layout.addWidget(card)

        self.main_layout.addLayout(cards_layout)

    def _build_recent_trips(self):
        """Section that will list recent trips. Currently shows an empty state."""
        # Section header row
        header_row = QHBoxLayout()

        header = QLabel("Recent Trips")
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet(f"color: {COLOURS['text_primary']}; border: none;")
        header_row.addWidget(header)
        header_row.addStretch()

        see_all_btn = QPushButton("See all →")
        see_all_btn.setCursor(Qt.PointingHandCursor)
        see_all_btn.setFont(QFont("Segoe UI", 9))
        see_all_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLOURS['accent']};
                border: none;
            }}
            QPushButton:hover {{ text-decoration: underline; }}
        """)
        see_all_btn.clicked.connect(lambda: self.navigate_to.emit(3))
        header_row.addWidget(see_all_btn)

        self.main_layout.addLayout(header_row)

        # Empty-state card
        empty_card = make_card()
        empty_card.setMinimumHeight(130)
        empty_layout = QVBoxLayout(empty_card)
        empty_layout.setAlignment(Qt.AlignCenter)
        empty_layout.setSpacing(8)

        empty_icon = QLabel("🧳")
        empty_icon.setFont(QFont("Segoe UI", 28))
        empty_icon.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(empty_icon)

        empty_title = QLabel("No trips planned yet")
        empty_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        empty_title.setStyleSheet(f"color: {COLOURS['text_primary']}; border: none;")
        empty_title.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(empty_title)

        empty_sub = QLabel("Plan your first trip and it will appear here.")
        empty_sub.setFont(QFont("Segoe UI", 9))
        empty_sub.setStyleSheet(f"color: {COLOURS['text_secondary']}; border: none;")
        empty_sub.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(empty_sub)

        self.main_layout.addWidget(empty_card)
