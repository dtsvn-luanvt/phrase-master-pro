import glob
import json
import os
from typing import Dict

from .models import Library, Phrase


class DataLoader:
    def __init__(self, data_dir: str, progress_file: str):
        self.data_dir = data_dir
        self.progress_file = progress_file

    def load_all(self) -> Library:
        progress_data = self._load_progress_file()
        phrases_map: Dict[str, Phrase] = {}
        json_files = sorted(glob.glob(os.path.join(self.data_dir, "*.json")))

        for file_path in json_files:
            try:
                with open(file_path, "r", encoding="utf-8") as file_handle:
                    data = json.load(file_handle)
                    if isinstance(data, list):
                        for item in data:
                            self._process_item(item, phrases_map, progress_data)
                    elif isinstance(data, dict):
                        self._process_item(data, phrases_map, progress_data)
            except Exception as exc:
                print(f"Error loading {file_path}: {exc}")

        return Library(list(phrases_map.values()))

    def _process_item(self, item: dict, phrases_map: Dict[str, Phrase], progress_data: dict) -> None:
        raw_phrase_text = str(item.get("phrase", ""))
        phrase_text = raw_phrase_text.strip()
        if not phrase_text:
            return

        if phrase_text not in phrases_map:
            progress = progress_data.get(phrase_text) or progress_data.get(raw_phrase_text)
            normalized_item = dict(item)
            normalized_item["phrase"] = phrase_text
            phrases_map[phrase_text] = Phrase.from_json(normalized_item, progress)

    def _load_progress_file(self) -> dict:
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, "r", encoding="utf-8") as file_handle:
                    return json.load(file_handle)
            except Exception as exc:
                print(f"Error loading progress file: {exc}")
        return {}

    def save_progress(self, library: Library) -> None:
        progress_data = {phrase.phrase: phrase.to_dict() for phrase in library.phrases}
        try:
            with open(self.progress_file, "w", encoding="utf-8") as file_handle:
                json.dump(progress_data, file_handle, indent=4, ensure_ascii=False)
        except Exception as exc:
            print(f"Error saving progress: {exc}")
