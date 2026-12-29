"""Gradio view and event adapters."""

from dataclasses import asdict

import gradio as gr

from presentation import TITLE, page, script
from service import ReviewService
from storage import StorageError


def build_ui(reviews: ReviewService, demo: bool) -> gr.Blocks:
    def submit(content):
        return asdict(reviews.submit(content))

    def stats(_):
        try:
            return [asdict(row) for row in reviews.statistics()]
        except StorageError:
            return None  # UI keeps the last successful view and offers a retry.

    if demo:
        html = page(
            "離線示範",
            "評論存於示範資料庫，請勿填寫個資",
            "離線模式用關鍵字模擬評分，不會傳給 Groq。使用同一台伺服器的人可查看共同統計。",
        )
    else:
        html = page(
            "Groq AI",
            "評論將傳給 Groq 分析，請勿填寫個資",
            "分析成功後，伺服器會保存評論與結果。所有使用者皆可查看彙總統計，網頁不公開原文。",
        )
    with gr.Blocks(title=TITLE, analytics_enabled=False, fill_width=True) as app:
        gr.HTML(
            html_template=html,
            js_on_load=script(),
            server_functions=[submit, stats],
            apply_default_css=False,
            elem_id="campus-app",
        )
    return app
