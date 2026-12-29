from ai_client import FakeAnalyzer
from service import ReviewService
from storage import ReviewStore


def test_submit_saves_review(tmp_path):
    reviews = ReviewService(ReviewStore(tmp_path / "test.sqlite3"), FakeAnalyzer("二餐|4|正面"))

    result = reviews.submit("二餐的咖哩飯很好吃")

    assert result.ok
    assert sum(row.count for row in reviews.statistics()) == 1
