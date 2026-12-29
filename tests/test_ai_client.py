
import pytest

from ai_client import Analysis, AIError, FakeAnalyzer, parse_reply


def test_parse_valid_ai_reply():
    """正常解析餐廳、評分及情緒。"""
    result = parse_reply("二餐|4|正面")

    assert result == Analysis("二餐", 4, "正面")


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        ("一餐|5|正面", Analysis("一餐", 5, "正面")),
        ("咖啡廳|3|中立", Analysis("咖啡廳", 3, "中立")),
        ("早餐店|2|負面", Analysis("早餐店", 2, "負面")),
    ],
)
def test_parse_different_valid_replies(reply, expected):
    """測試不同餐廳及評分。"""
    assert parse_reply(reply) == expected


def test_invalid_restaurant_returns_none():
    result = parse_reply("不存在的餐廳|4|正面")

    assert result.restaurant is None


def test_invalid_rating_returns_none():
    result = parse_reply("二餐|6|正面")

    assert result.rating is None


def test_invalid_sentiment_returns_none():
    result = parse_reply("二餐|4|開心")

    assert result.sentiment is None


def test_invalid_format_raises_ai_error():
    with pytest.raises(AIError):
        parse_reply("二餐|4")


def test_mixed_positive_and_negative_opinions_are_neutral():
    """褒貶混合時，FakeAnalyzer 應判定中立。"""
    analyzer = FakeAnalyzer()

    result = analyzer("二餐很好吃，但是服務很差")

    assert result.restaurant == "二餐"
    assert result.rating == 3
    assert result.sentiment == "中立"


def test_fake_analyzer_does_not_need_api_key():
    """使用假 AI，不需要呼叫 Groq。"""
    analyzer = FakeAnalyzer("二餐|4|正面")

    result = analyzer("今天去二餐")

    assert result == Analysis("二餐", 4, "正面")
