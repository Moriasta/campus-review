"""Choose a mode and wire the Gradio application to its dependencies."""

import argparse
import os
from pathlib import Path

from dotenv import dotenv_values

from ai_client import FakeAnalyzer, GroqAnalyzer
from config import DATABASE, DEMO_DATABASE
from presentation import asset
from service import ReviewService
from storage import ReviewStore
from ui import build_ui

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="食光筆記")
    parser.add_argument("--mode", choices=["auto", "groq", "demo"], default="auto")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    env_file = ROOT / ".env"
    if args.mode != "demo" and not os.environ.get("GROQ_API_KEY"):
        key = dotenv_values(env_file, interpolate=False).get("GROQ_API_KEY")
        if key:
            os.environ["GROQ_API_KEY"] = key
    demo = args.mode == "demo" or (
        args.mode == "auto" and not os.environ.get("GROQ_API_KEY", "").strip()
    )
    store = ReviewStore(ROOT / (DEMO_DATABASE if demo else DATABASE))
    reviews = ReviewService(store, FakeAnalyzer() if demo else GroqAnalyzer())
    app = build_ui(reviews, demo)
    app.launch(
        server_name=args.host,
        server_port=args.port,
        css=asset("style.css"),
        share=False,
        show_error=False,
        footer_links=[],
        enable_monitoring=False,
        run_history=False,
        strict_cors=True,
        max_file_size=1,
        blocked_paths=[str(env_file), str(ROOT / "data"), str(ROOT / ".git")],
    )


if __name__ == "__main__":
    main()
