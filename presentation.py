"""Shared, trusted templates. Never insert submitted text or model replies here."""

import json
from pathlib import Path

from config import MAX_LENGTH, RESTAURANTS

WEB = Path(__file__).resolve().parent / "web"
TITLE = "食光筆記｜AI 校園餐廳評論"


def asset(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def page(mode: str, privacy: str, about: str) -> str:
    return (
        asset("view.html")
        .replace("@@MODE@@", mode)
        .replace("@@PRIVACY@@", privacy)
        .replace("@@ABOUT@@", about)
        .replace("@@LIMIT@@", str(MAX_LENGTH))
        .replace("@@HERO@@", asset("hero.svg"))
    )


def script() -> str:
    names = json.dumps(RESTAURANTS, ensure_ascii=False)
    return asset("ui.js") + f'\nmount(element.querySelector("#canteen"), server, {names}, {MAX_LENGTH});'
