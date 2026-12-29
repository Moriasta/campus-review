"""Application rules. Inputs from both the user and the model are untrusted."""

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from ai_client import AIError, Analysis
from config import MAX_LENGTH, RESTAURANTS, SENTIMENTS
from storage import ReviewStore, StorageError

AI_FAILURE = "AI 暫時無法回應，請稍後再試。"
UNKNOWN = "請說明是哪一間餐廳（例如：一餐、二餐、咖啡廳）。"
STORAGE_FAILURE = "資料庫暫時無法使用，請稍後再試。"


@dataclass(frozen=True)
class Result:
    ok: bool
    message: str


@dataclass(frozen=True)
class Stat:
    name: str
    count: int
    average: str
    positive: int


class ReviewService:
    def __init__(self, store: ReviewStore, analyze: Callable[[str], Analysis]):
        self.store = store
        self.analyze = analyze

    def submit(self, text: str) -> Result:
        if not isinstance(text, str) or not text.strip():
            return Result(False, "請輸入評論內容。")
        if len(text) > MAX_LENGTH:
            return Result(False, f"評論太長，請在 {MAX_LENGTH} 字以內。")
        if "\x00" in text or any(0xD800 <= ord(c) <= 0xDFFF for c in text):
            return Result(False, "評論含有無效字元，請修改後再試。")
        content = text.strip()
        try:
            reply = self.analyze(content)
        except AIError:
            return Result(False, AI_FAILURE)
        if reply.restaurant not in RESTAURANTS:
            return Result(False, UNKNOWN)
        name = reply.restaurant
        rating = reply.rating
        if type(rating) is not int or not 1 <= rating <= 5:
            rating = 3
        mood = reply.sentiment if reply.sentiment in SENTIMENTS else "中立"
        try:
            number = self.store.add(content, name, rating, mood)
        except StorageError:
            return Result(False, STORAGE_FAILURE)
        return Result(True, f"已收到第 {number} 則評論：{name} {rating} 分（{mood}）。謝謝你的回饋！")

    def statistics(self) -> list[Stat]:
        totals = self.store.totals("正面")
        rows = []
        for name in RESTAURANTS:
            count, total, positive = totals.get(name, (0, 0, 0))
            value = "無"
            if count:
                value = str((Decimal(total) / count).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
            rows.append(Stat(name, count, value, positive))
        # Stable sort preserves list order for ties. Compare the displayed values.
        return sorted(rows, key=lambda r: (float(r.average) if r.count else 0, r.count), reverse=True)
