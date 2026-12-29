"""Application constants. List order is the final ranking tie-breaker."""

RESTAURANTS = ("一餐", "二餐", "咖啡廳", "三餐", "便利商店", "早餐店", "麵包坊")
SENTIMENTS = ("正面", "中立", "負面")
MAX_LENGTH = 150
MODEL_NAME = "openai/gpt-oss-20b"
DATABASE = "data/reviews.sqlite3"
DEMO_DATABASE = "data/demo.sqlite3"
