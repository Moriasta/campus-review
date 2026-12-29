from concurrent.futures import ThreadPoolExecutor

import pytest

from ai_client import AIError, FakeAnalyzer
from service import ReviewService
from storage import ReviewStore

REPLY = "二餐|4|正面"


@pytest.fixture
def store(tmp_path):
    return ReviewStore(tmp_path / "test.sqlite3")


def saved(store):
    return sum(count for count, _, _ in store.totals("正面").values())


@pytest.mark.parametrize(
    "text, message",
    [
        ("", "請輸入評論內容。"),
        (" \n\t　", "請輸入評論內容。"),
        ("好" * 151, "評論太長，請在 150 字以內。"),
    ],
)
def test_invalid_input_never_reaches_ai(store, text, message):
    def analyze(_):
        pytest.fail("不合格的評論不應送往 AI")

    result = ReviewService(store, analyze).submit(text)

    assert not result.ok
    assert result.message == message
    assert saved(store) == 0


def test_accepts_exactly_150_characters(store):
    assert ReviewService(store, FakeAnalyzer(REPLY)).submit("好" * 150).ok
    assert saved(store) == 1


def test_ai_failure_hides_details_and_saves_nothing(store):
    def analyze(content):
        raise AIError(f"secret-key {content}")

    result = ReviewService(store, analyze).submit("二餐很好吃")

    assert not result.ok
    assert result.message == "AI 暫時無法回應，請稍後再試。"
    assert saved(store) == 0


def test_unknown_restaurant_is_not_saved(store):
    result = ReviewService(store, FakeAnalyzer("未知|4|正面")).submit("很好吃")

    assert not result.ok
    assert result.message == "請說明是哪一間餐廳（例如：一餐、二餐、咖啡廳）。"
    assert saved(store) == 0


def test_results_do_not_expose_review_text(store):
    reviews = ReviewService(store, FakeAnalyzer(REPLY))
    text = "二餐很好吃，我是王小明"

    result = reviews.submit(text)

    assert "王小明" not in result.message
    assert "王小明" not in repr(reviews.statistics())


def test_simultaneous_submissions_are_all_saved(store):
    reviews = ReviewService(store, FakeAnalyzer(REPLY))

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(reviews.submit, ["二餐很好吃"] * 20))

    expected = {f"已收到第 {n} 則評論：二餐 4 分（正面）。謝謝你的回饋！" for n in range(1, 21)}
    assert {result.message for result in results} == expected
    assert saved(store) == 20
