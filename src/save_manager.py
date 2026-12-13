"""Чтение и запись слотов сохранения в JSON."""

# json - формат текстового файла для хранения данных
import json
from dataclasses import asdict, dataclass

import settings


# dataclass сам создаёт __init__ по списку полей
@dataclass
class SaveSlot:
    """Данные одного сохранения."""

    high_score: int = 0
    best_time: int = 0
    runs: int = 0
    last_character: str = ""


class SaveManager:
    """Управляет тремя слотами сохранения."""

    def __init__(self, path=settings.SAVE_PATH):
        self.path = path
        self.slots = self._load()

    @property
    def best_score(self):
        """Лучший счёт среди всех слотов."""
        # Максимум по непустым слотам; default=0, если все пустые
        return max((slot.high_score for slot in self.slots if slot), default=0)

    def open_slot(self, index):
        """Создаёт слот, если он пуст."""
        if self.slots[index] is None:
            self.slots[index] = SaveSlot()
            self.save()

    def delete_slot(self, index):
        """Очищает слот."""
        self.slots[index] = None
        self.save()

    def start_run(self, index, character_key):
        """Отмечает начало забега."""
        self.open_slot(index)
        slot = self.slots[index]
        slot.runs += 1
        slot.last_character = character_key
        self.save()

    def finish_run(self, index, score, seconds):
        """Обновляет рекорды после забега."""
        slot = self.slots[index]
        # max оставляет лучший из старого и нового результата
        slot.high_score = max(slot.high_score, score)
        slot.best_time = max(slot.best_time, seconds)
        self.save()

    def save(self):
        """Записывает слоты в файл. Возвращает False при ошибке диска."""
        # asdict превращает объект слота в словарь, пустой слот станет null
        data = {"slots": [asdict(s) if s else None for s in self.slots]}
        # Сначала пишем во временный файл, чтобы не испортить сохранение
        temporary = self.path.with_suffix(".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
            # Затем одним действием заменяем им настоящий файл
            temporary.replace(self.path)
        # Ошибка диска не должна ронять игру
        except OSError:
            return False
        return True

    def _load(self):
        count = settings.SAVE_SLOT_COUNT
        try:
            # Читаем файл и превращаем текст в словарь Python
            data = json.loads(self.path.read_text(encoding="utf-8"))
            slots = [
                self._parse(item) if item is not None else None
                for item in data["slots"][:count]
            ]
        # Нет файла или он повреждён: начинаем с пустых слотов
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return [None] * count
        return slots + [None] * (count - len(slots))

    @staticmethod
    def _parse(item):
        return SaveSlot(
            high_score=int(item.get("high_score", 0)),
            best_time=int(item.get("best_time", 0)),
            runs=int(item.get("runs", 0)),
            last_character=str(item.get("last_character", "")),
        )
