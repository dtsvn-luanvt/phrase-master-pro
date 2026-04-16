from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import random
from typing import List, Optional


class PhraseStatus(Enum):
    NEW = "New"
    LEARNING = "Learning"
    REVIEW = "Review"
    MASTERED = "Mastered"


@dataclass
class Phrase:
    phrase: str
    translation_vi: str
    meaning_en: str
    usage: str
    examples: List[str]
    status: PhraseStatus = PhraseStatus.NEW
    interval: int = 0
    ease_factor: float = 2.5
    next_review: datetime = field(default_factory=datetime.now)

    def mark_known(self) -> None:
        if self.status == PhraseStatus.NEW:
            self.status = PhraseStatus.LEARNING
            self.interval = 1
        elif self.status == PhraseStatus.LEARNING:
            self.status = PhraseStatus.REVIEW
            self.interval = 3
        elif self.status == PhraseStatus.REVIEW:
            self.interval = max(6, int(self.interval * self.ease_factor))
            if self.interval >= 21:
                self.status = PhraseStatus.MASTERED

        self.next_review = datetime.now() + timedelta(days=self.interval)

    def mark_review_later(self) -> None:
        self.status = PhraseStatus.LEARNING
        self.interval = 0
        self.next_review = datetime.now()

    def is_due(self, reference: Optional[datetime] = None) -> bool:
        reference = reference or datetime.now()
        return self.status != PhraseStatus.MASTERED and self.next_review.date() <= reference.date()

    def next_review_label(self, reference: Optional[datetime] = None) -> str:
        reference = reference or datetime.now()
        if self.status == PhraseStatus.MASTERED:
            return "Mastered"
        if self.is_due(reference):
            return "Due today"
        return self.next_review.strftime("%b %d")

    def searchable_text(self) -> str:
        return " ".join(
            [self.phrase, self.translation_vi, self.meaning_en, self.usage, *self.examples]
        ).lower()

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "interval": self.interval,
            "ease_factor": self.ease_factor,
            "next_review": self.next_review.isoformat(),
        }

    @classmethod
    def from_json(cls, data: dict, progress: Optional[dict] = None) -> "Phrase":
        phrase = cls(
            phrase=str(data.get("phrase", "")).strip(),
            translation_vi=str(data.get("translation_vi", "")).strip(),
            meaning_en=str(data.get("meaning_en", "")).strip(),
            usage=str(data.get("usage", "")).strip(),
            examples=[
                example.strip()
                for example in data.get("examples", [])
                if isinstance(example, str) and example.strip()
            ],
        )

        if progress:
            phrase.status = PhraseStatus(progress.get("status", PhraseStatus.NEW.value))
            phrase.interval = progress.get("interval", 0)
            phrase.ease_factor = progress.get("ease_factor", 2.5)
            phrase.next_review = datetime.fromisoformat(
                progress.get("next_review", datetime.now().isoformat())
            )

        return phrase


class Library:
    DUE_TODAY_FILTER = "Due today"

    def __init__(self, phrases: List[Phrase]):
        self.phrases = sorted(phrases, key=lambda phrase: phrase.phrase.lower())
        self.filtered_phrases = list(self.phrases)
        self._current_index = 0
        self.active_status_filter = "All"
        self.active_search_query = ""

    def filter(self, status_filter: Optional[str] = None, search_query: str = "") -> None:
        reference = datetime.now()
        self.active_status_filter = status_filter or "All"
        self.active_search_query = search_query.strip().lower()

        self.filtered_phrases = [
            phrase
            for phrase in self.phrases
            if self._matches_status_filter(phrase, self.active_status_filter, reference)
            and self._matches_search_query(phrase, self.active_search_query)
        ]
        self._current_index = 0

    def _matches_status_filter(
        self, phrase: Phrase, status_filter: str, reference: datetime
    ) -> bool:
        if status_filter == "All":
            return True
        if status_filter == self.DUE_TODAY_FILTER:
            return phrase.is_due(reference)
        return phrase.status.value == status_filter

    def _matches_search_query(self, phrase: Phrase, search_query: str) -> bool:
        if not search_query:
            return True
        return search_query in phrase.searchable_text()

    def shuffle(self) -> None:
        random.shuffle(self.filtered_phrases)
        self._current_index = 0

    def get_current(self) -> Optional[Phrase]:
        if not self.filtered_phrases:
            return None
        return self.filtered_phrases[self._current_index]

    def next(self) -> None:
        if self.filtered_phrases:
            self._current_index = (self._current_index + 1) % len(self.filtered_phrases)

    def prev(self) -> None:
        if self.filtered_phrases:
            self._current_index = (self._current_index - 1) % len(self.filtered_phrases)

    def set_current_index(self, index: int) -> None:
        if 0 <= index < len(self.filtered_phrases):
            self._current_index = index

    def status_counts(self) -> dict[str, int]:
        reference = datetime.now()
        counts = {"All": len(self.phrases), self.DUE_TODAY_FILTER: 0}

        for status in PhraseStatus:
            counts[status.value] = 0

        for phrase in self.phrases:
            counts[phrase.status.value] += 1
            if phrase.is_due(reference):
                counts[self.DUE_TODAY_FILTER] += 1

        return counts

    @property
    def current_index(self) -> int:
        return self._current_index

    @property
    def total_count(self) -> int:
        return len(self.filtered_phrases)
