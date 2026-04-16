from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QKeyEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .models import Library, Phrase, PhraseStatus


class MetricCard(QFrame):
    def __init__(self, title: str, accent: str):
        super().__init__()
        self.setObjectName("metricCard")
        self.setProperty("accent", accent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(4)

        self.title_label = QLabel(title.upper())
        self.title_label.setObjectName("metricTitle")

        self.value_label = QLabel("0")
        self.value_label.setObjectName("metricValue")

        self.caption_label = QLabel("")
        self.caption_label.setObjectName("metricCaption")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.caption_label)
        layout.addStretch()

    def set_value(self, value: str, caption: str) -> None:
        self.value_label.setText(value)
        self.caption_label.setText(caption)


class FlashcardWidget(QWidget):
    known_clicked = pyqtSignal()
    review_later_clicked = pyqtSignal()
    meaning_visibility_changed = pyqtSignal(bool)

    def __init__(self):
        super().__init__()

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.card_frame = QFrame()
        self.card_frame.setObjectName("cardFrame")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 12)
        shadow.setColor(QColor(16, 37, 61, 35))
        self.card_frame.setGraphicsEffect(shadow)

        self.layout = QVBoxLayout(self.card_frame)
        self.layout.setContentsMargins(36, 32, 36, 28)
        self.layout.setSpacing(18)
        self.main_layout.addWidget(self.card_frame)
        self.main_layout.setStretch(0, 1)

        self.header_layout = QHBoxLayout()
        self.header_layout.setSpacing(10)

        self.eyebrow_label = QLabel("STUDY CARD")
        self.eyebrow_label.setObjectName("eyebrowLabel")

        self.status_badge = QLabel("New")
        self.status_badge.setObjectName("statusBadge")

        self.schedule_badge = QLabel("Due today")
        self.schedule_badge.setObjectName("scheduleBadge")

        self.header_layout.addWidget(self.eyebrow_label)
        self.header_layout.addStretch()
        self.header_layout.addWidget(self.status_badge)
        self.header_layout.addWidget(self.schedule_badge)
        self.layout.addLayout(self.header_layout)

        self.phrase_label = QLabel("Loading...")
        self.phrase_label.setObjectName("phraseLabel")
        self.phrase_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.phrase_label.setWordWrap(True)
        self.phrase_label.setMinimumHeight(88)
        self.phrase_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.layout.addWidget(self.phrase_label)

        self.card_meta_label = QLabel("Phrase 0 of 0")
        self.card_meta_label.setObjectName("cardMeta")
        self.card_meta_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.card_meta_label)

        self.meaning_container = QWidget()
        self.meaning_container.setObjectName("meaningContainer")
        self.meaning_layout = QGridLayout(self.meaning_container)
        self.meaning_layout.setContentsMargins(0, 0, 0, 0)
        self.meaning_layout.setHorizontalSpacing(12)
        self.meaning_layout.setVerticalSpacing(12)

        translation_section, self.translation_label = self._create_section("Vietnamese")
        meaning_section, self.meaning_en_label = self._create_section("Meaning")
        usage_section, self.usage_label = self._create_section("Usage")
        examples_section, self.examples_label = self._create_section("Examples")

        self.meaning_layout.addWidget(translation_section, 0, 0)
        self.meaning_layout.addWidget(meaning_section, 0, 1)
        self.meaning_layout.addWidget(usage_section, 1, 0)
        self.meaning_layout.addWidget(examples_section, 1, 1)
        self.meaning_layout.setColumnStretch(0, 1)
        self.meaning_layout.setColumnStretch(1, 1)

        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("meaningScroll")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.meaning_container)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.layout.addWidget(self.scroll_area)
        self.layout.setStretchFactor(self.scroll_area, 1)
        self.scroll_area.hide()

        self.show_meaning_btn = QPushButton("Reveal details")
        self.show_meaning_btn.setObjectName("primaryAction")
        self.show_meaning_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.layout.addWidget(self.show_meaning_btn)

        self.srs_layout = QHBoxLayout()
        self.srs_layout.setSpacing(12)

        self.review_later_btn = QPushButton("Needs review")
        self.review_later_btn.setObjectName("warningAction")
        self.review_later_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.known_btn = QPushButton("I know this")
        self.known_btn.setObjectName("positiveAction")
        self.known_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.srs_layout.addWidget(self.review_later_btn)
        self.srs_layout.addWidget(self.known_btn)

        self.srs_widget = QWidget()
        self.srs_widget.setLayout(self.srs_layout)
        self.layout.addWidget(self.srs_widget)
        self.srs_widget.hide()

        self.shortcut_hint = QLabel("Space reveal   Left previous   Right next   K known   R review later")
        self.shortcut_hint.setObjectName("keyHint")
        self.shortcut_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.shortcut_hint)

        self.show_meaning_btn.clicked.connect(self.show_meaning)
        self.known_btn.clicked.connect(self.known_clicked.emit)
        self.review_later_btn.clicked.connect(self.review_later_clicked.emit)

    def _create_section(self, title: str) -> tuple[QFrame, QLabel]:
        frame = QFrame()
        frame.setObjectName("sectionCard")

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)

        title_label = QLabel(title.upper())
        title_label.setObjectName("sectionTitle")

        body_label = QLabel()
        body_label.setObjectName("sectionBody")
        body_label.setWordWrap(True)
        body_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        layout.addWidget(title_label)
        layout.addWidget(body_label)
        return frame, body_label

    def update_phrase(self, phrase: Phrase, position_text: str) -> None:
        self.phrase_label.setText(phrase.phrase.strip())
        self.translation_label.setText(phrase.translation_vi)
        self.meaning_en_label.setText(phrase.meaning_en)
        self.usage_label.setText(phrase.usage)
        self.examples_label.setText("\n".join(f"- {example}" for example in phrase.examples))
        self.card_meta_label.setText(position_text)
        self.status_badge.setText(phrase.status.value)
        self.schedule_badge.setText(phrase.next_review_label())
        self.hide_meaning()
        self._set_phrase_enabled(True)

    def set_empty_state(self, title: str, message: str) -> None:
        self.phrase_label.setText(title)
        self.translation_label.setText(message)
        self.meaning_en_label.setText("Change the filter or clear the search to bring cards back into view.")
        self.usage_label.setText("The study controls will reactivate as soon as a phrase is available.")
        self.examples_label.setText("- Adjust the queue from the left sidebar\n- Shuffle after narrowing the list")
        self.card_meta_label.setText("Phrase 0 of 0")
        self.status_badge.setText("Empty")
        self.schedule_badge.setText("No matches")
        self.scroll_area.show()
        self.srs_widget.hide()
        self.show_meaning_btn.hide()
        self._set_phrase_enabled(False)

    def show_meaning(self) -> None:
        self.scroll_area.show()
        self.srs_widget.show()
        self.show_meaning_btn.hide()
        self.shortcut_hint.hide()
        self.meaning_visibility_changed.emit(True)

    def hide_meaning(self) -> None:
        self.scroll_area.hide()
        self.srs_widget.hide()
        self.show_meaning_btn.show()
        self.shortcut_hint.show()
        self.meaning_visibility_changed.emit(False)

    def _set_phrase_enabled(self, enabled: bool) -> None:
        self.show_meaning_btn.setEnabled(enabled)
        self.known_btn.setEnabled(enabled)
        self.review_later_btn.setEnabled(enabled)


class MainWindow(QMainWindow):
    def __init__(self, library: Library):
        super().__init__()
        self.library = library

        self.setWindowTitle("Phrase Master Pro")
        self.setMinimumSize(1240, 780)

        self.central_widget = QWidget()
        self.central_widget.setObjectName("shell")
        self.setCentralWidget(self.central_widget)

        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(18, 18, 18, 18)
        self.main_layout.setSpacing(18)

        self.sidebar = self._create_sidebar()
        self.main_layout.addWidget(self.sidebar, 1)

        self.content_area = self._create_content_area()
        self.main_layout.addWidget(self.content_area, 3)

        self.prev_btn.clicked.connect(self.show_prev)
        self.next_btn.clicked.connect(self.show_next)
        self.shuffle_btn.clicked.connect(self.shuffle)
        self.flashcard.known_clicked.connect(self.mark_known)
        self.flashcard.review_later_clicked.connect(self.mark_review_later)
        self.flashcard.meaning_visibility_changed.connect(self.set_focus_mode)
        self.filter_combo.currentTextChanged.connect(self.apply_filters)
        self.search_input.textChanged.connect(self.apply_filters)

        initial_counts = self.library.status_counts()
        initial_filter = Library.DUE_TODAY_FILTER if initial_counts[Library.DUE_TODAY_FILTER] else "All"
        self.filter_combo.setCurrentText(initial_filter)
        self.apply_filters()

    def _create_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        app_title = QLabel("Phrase Master Pro")
        app_title.setObjectName("appTitle")

        app_subtitle = QLabel("Focused English phrase practice with spaced repetition.")
        app_subtitle.setObjectName("appSubtitle")
        app_subtitle.setWordWrap(True)

        search_label = QLabel("SEARCH")
        search_label.setObjectName("sidebarSectionLabel")

        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("Search phrase, meaning, or usage")
        self.search_input.setClearButtonEnabled(True)

        filter_label = QLabel("STATUS")
        filter_label.setObjectName("sidebarSectionLabel")

        self.filter_combo = QComboBox()
        self.filter_combo.setObjectName("filterCombo")
        self.filter_combo.addItems([Library.DUE_TODAY_FILTER, "All"] + [status.value for status in PhraseStatus])

        self.queue_label = QLabel("0 phrases in current view")
        self.queue_label.setObjectName("queueLabel")

        self.phrase_list = QListWidget()
        self.phrase_list.setObjectName("phraseList")
        self.phrase_list.currentRowChanged.connect(self.on_phrase_selected)

        sidebar_tip = QLabel("Tip: click a phrase to jump directly into that card.")
        sidebar_tip.setObjectName("sidebarTip")
        sidebar_tip.setWordWrap(True)

        layout.addWidget(app_title)
        layout.addWidget(app_subtitle)
        layout.addSpacing(8)
        layout.addWidget(search_label)
        layout.addWidget(self.search_input)
        layout.addWidget(filter_label)
        layout.addWidget(self.filter_combo)
        layout.addWidget(self.queue_label)
        layout.addWidget(self.phrase_list, 1)
        layout.addWidget(sidebar_tip)

        return sidebar

    def _create_content_area(self) -> QFrame:
        content_area = QFrame()
        content_area.setObjectName("contentArea")

        self.content_layout = QVBoxLayout(content_area)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(14)

        self.overview_panel = QFrame()
        self.overview_panel.setObjectName("overviewPanel")
        overview_layout = QVBoxLayout(self.overview_panel)
        overview_layout.setContentsMargins(0, 0, 0, 0)
        overview_layout.setSpacing(14)

        eyebrow = QLabel("STUDY DASHBOARD")
        eyebrow.setObjectName("pageEyebrow")

        page_title = QLabel("Professional review flow, cleaner focus.")
        page_title.setObjectName("pageTitle")

        page_subtitle = QLabel("Search the deck, narrow the queue, and work through phrases without visual clutter.")
        page_subtitle.setObjectName("pageSubtitle")
        page_subtitle.setWordWrap(True)

        overview_layout.addWidget(eyebrow)
        overview_layout.addWidget(page_title)
        overview_layout.addWidget(page_subtitle)

        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(12)

        self.due_card = MetricCard("Due Today", "teal")
        self.learning_card = MetricCard("Learning", "navy")
        self.review_card = MetricCard("Review", "amber")
        self.mastered_card = MetricCard("Mastered", "green")

        metrics_layout.addWidget(self.due_card)
        metrics_layout.addWidget(self.learning_card)
        metrics_layout.addWidget(self.review_card)
        metrics_layout.addWidget(self.mastered_card)
        overview_layout.addLayout(metrics_layout)

        progress_panel = QFrame()
        progress_panel.setObjectName("progressPanel")
        progress_layout = QVBoxLayout(progress_panel)
        progress_layout.setContentsMargins(18, 16, 18, 16)
        progress_layout.setSpacing(10)

        progress_header = QHBoxLayout()
        progress_header.setSpacing(12)

        progress_text_layout = QVBoxLayout()
        progress_text_layout.setContentsMargins(0, 0, 0, 0)
        progress_text_layout.setSpacing(2)

        progress_title = QLabel("Session Progress")
        progress_title.setObjectName("panelTitle")

        self.collection_summary_label = QLabel("0 total phrases.")
        self.collection_summary_label.setObjectName("progressLabel")

        progress_text_layout.addWidget(progress_title)
        progress_text_layout.addWidget(self.collection_summary_label)

        self.progress_value_label = QLabel("0 / 0")
        self.progress_value_label.setObjectName("progressValueLabel")
        self.progress_value_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        progress_header.addLayout(progress_text_layout)
        progress_header.addStretch()
        progress_header.addWidget(self.progress_value_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)

        progress_layout.addLayout(progress_header)
        progress_layout.addWidget(self.progress_bar)
        overview_layout.addWidget(progress_panel)

        self.flashcard = FlashcardWidget()

        self.study_splitter = QSplitter(Qt.Orientation.Vertical)
        self.study_splitter.setObjectName("studySplitter")
        self.study_splitter.setChildrenCollapsible(False)
        self.study_splitter.setHandleWidth(8)
        self.study_splitter.addWidget(self.overview_panel)
        self.study_splitter.addWidget(self.flashcard)
        self.study_splitter.setStretchFactor(0, 0)
        self.study_splitter.setStretchFactor(1, 1)
        self.study_splitter.setSizes([210, 520])

        self.content_layout.addWidget(self.study_splitter, 1)

        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(12)

        self.prev_btn = QPushButton("Previous")
        self.prev_btn.setObjectName("navButton")
        self.prev_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.shuffle_btn = QPushButton("Shuffle Deck")
        self.shuffle_btn.setObjectName("navButton")
        self.shuffle_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.next_btn = QPushButton("Next")
        self.next_btn.setObjectName("navButton")
        self.next_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        nav_layout.addStretch()
        nav_layout.addWidget(self.prev_btn)
        nav_layout.addWidget(self.shuffle_btn)
        nav_layout.addWidget(self.next_btn)
        nav_layout.addStretch()
        self.content_layout.addLayout(nav_layout)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusFooter")
        self.content_layout.addWidget(self.status_label)

        return content_area

    def populate_list(self) -> None:
        self.phrase_list.blockSignals(True)
        self.phrase_list.clear()

        for phrase in self.library.filtered_phrases:
            item = QListWidgetItem(phrase.phrase.strip())
            item.setToolTip(phrase.meaning_en)
            self.phrase_list.addItem(item)

        self.phrase_list.blockSignals(False)

    def on_phrase_selected(self, index: int) -> None:
        if index != -1 and index != self.library.current_index:
            self.library.set_current_index(index)
            self.update_view()

    def apply_filters(self) -> None:
        self.library.filter(self.filter_combo.currentText(), self.search_input.text())
        self.populate_list()
        self.update_view()

    def refresh_dashboard(self) -> None:
        counts = self.library.status_counts()
        total = counts["All"]
        completion = round((counts[PhraseStatus.MASTERED.value] / total) * 100) if total else 0

        self.due_card.set_value(str(counts[Library.DUE_TODAY_FILTER]), "ready now")
        self.learning_card.set_value(str(counts[PhraseStatus.LEARNING.value]), "active cards")
        self.review_card.set_value(str(counts[PhraseStatus.REVIEW.value]), "scheduled next")
        self.mastered_card.set_value(str(counts[PhraseStatus.MASTERED.value]), f"{completion}% complete")

        self.queue_label.setText(f"{self.library.total_count} phrases in current view")
        self.collection_summary_label.setText(f"{total} total phrases. {completion}% mastered overall.")

    def update_view(self) -> None:
        self.refresh_dashboard()
        current = self.library.get_current()

        if current:
            position = f"Phrase {self.library.current_index + 1} of {self.library.total_count}"
            self.flashcard.update_phrase(current, position)

            progress = int(((self.library.current_index + 1) / self.library.total_count) * 100)
            self.progress_bar.setValue(progress)
            self.progress_value_label.setText(f"{self.library.current_index + 1} / {self.library.total_count}")
            self.status_label.setText(
                f"{current.status.value} card. Next review: {current.next_review_label()}."
            )

            self.phrase_list.blockSignals(True)
            self.phrase_list.setCurrentRow(self.library.current_index)
            self.phrase_list.blockSignals(False)
        else:
            self.flashcard.set_empty_state(
                "No phrases match this view",
                "Try a broader filter or a shorter search query.",
            )
            self.progress_bar.setValue(0)
            self.progress_value_label.setText("0 / 0")
            self.status_label.setText("No phrases available in the current queue.")

            self.phrase_list.blockSignals(True)
            self.phrase_list.setCurrentRow(-1)
            self.phrase_list.blockSignals(False)

    def show_next(self) -> None:
        self.library.next()
        self.update_view()

    def show_prev(self) -> None:
        self.library.prev()
        self.update_view()

    def shuffle(self) -> None:
        self.library.shuffle()
        self.populate_list()
        self.update_view()

    def mark_known(self) -> None:
        current = self.library.get_current()
        if current:
            current.mark_known()
            self._advance_after_update(current)

    def mark_review_later(self) -> None:
        current = self.library.get_current()
        if current:
            current.mark_review_later()
            self._advance_after_update(current)

    def set_focus_mode(self, enabled: bool) -> None:
        self.overview_panel.setVisible(not enabled)
        if enabled:
            self.study_splitter.setSizes([0, 1])
        else:
            self.study_splitter.setSizes([210, 520])

    def _advance_after_update(self, previous_phrase: Phrase) -> None:
        previous_index = self.library.current_index
        self.library.filter(self.filter_combo.currentText(), self.search_input.text())

        if self.library.total_count:
            if previous_phrase in self.library.filtered_phrases:
                next_index = (self.library.filtered_phrases.index(previous_phrase) + 1) % self.library.total_count
            else:
                next_index = min(previous_index, self.library.total_count - 1)
            self.library.set_current_index(next_index)

        self.populate_list()
        self.update_view()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if isinstance(self.focusWidget(), QLineEdit):
            super().keyPressEvent(event)
            return

        if event.key() == Qt.Key.Key_Space and self.flashcard.show_meaning_btn.isVisible():
            self.flashcard.show_meaning()
        elif event.key() == Qt.Key.Key_Left:
            self.show_prev()
        elif event.key() == Qt.Key.Key_Right:
            self.show_next()
        elif event.key() == Qt.Key.Key_K and not self.flashcard.show_meaning_btn.isVisible():
            self.mark_known()
        elif event.key() == Qt.Key.Key_R and not self.flashcard.show_meaning_btn.isVisible():
            self.mark_review_later()

        super().keyPressEvent(event)
