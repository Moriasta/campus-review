from ai_client import FakeAnalyzer
from config import RESTAURANTS
from service import Result, ReviewService, Stat
from storage import ReviewStore


def test_submit_uses_defaults_and_thanks_reviewer(tmp_path):
    store = ReviewStore(tmp_path / "reviews.sqlite3")
    service = ReviewService(store, FakeAnalyzer("二餐|8|其他"))

    result = service.submit("二餐的咖哩飯還可以")

    assert result == Result(True, "已收到第 1 則評論：二餐 3 分（中立）。謝謝你的回饋！")
    assert service.statistics()[0] == Stat("二餐", 1, "3.0", 0)


def test_statistics_round_and_sort_reviews(tmp_path):
    store = ReviewStore(tmp_path / "reviews.sqlite3")
    replies = {
        "咖啡廳的拿鐵好喝": "咖啡廳|4|正面",
        "一餐的便當好吃": "一餐|4|正面",
        "二餐的咖哩飯還可以": "二餐|3|中立",
        "二餐的咖哩飯非常好吃": "二餐|5|正面",
        "三餐的炒飯好吃": "三餐|4|正面",
        "三餐的炒飯份量很多": "三餐|4|正面",
        "三餐的炒飯還可以": "三餐|4|中立",
        "三餐的炒飯非常好吃": "三餐|5|正面",
    }

    def analyze(content):
        return FakeAnalyzer(replies[content])(content)

    service = ReviewService(store, analyze)
    for review in replies:
        assert service.submit(review).ok

    assert service.statistics() == [
        Stat("三餐", 4, "4.3", 3),
        Stat("二餐", 2, "4.0", 1),
        Stat("一餐", 1, "4.0", 1),
        Stat("咖啡廳", 1, "4.0", 1),
        *[
            Stat(name, 0, "無", 0)
            for name in RESTAURANTS
            if name not in {"一餐", "二餐", "咖啡廳", "三餐"}
        ],
    ]
