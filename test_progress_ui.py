import asyncio
import os

import cv2
import numpy as np

import safe_repo.core.func as func_module
from safe_repo.core.func import (
    ANIMATED_STICKER_1,
    ANIMATED_STICKER_4,
    PROGRESS_STICKERS,
    THEME_STYLES,
    ProgressSession,
    choose_progress_style,
    get_link,
    get_message_link,
    progress_bar,
    start_loading_animation,
    stop_loading_animation,
    screenshot,
)


def test_progress_sessions_offer_twelve_visual_styles():
    assert len(THEME_STYLES) == 12
    assert 0 <= ProgressSession().style_index < 12


def test_progress_stickers_show_once_before_the_cycle_repeats():
    session = ProgressSession()
    stickers = [session.next_sticker() for _ in range(len(PROGRESS_STICKERS))]

    assert len(PROGRESS_STICKERS) == 40
    assert len(set(stickers)) == 40
    assert session.next_sticker() != stickers[-1]


def test_loading_stickers_alternate_once_per_new_task():
    first = ProgressSession()
    second = ProgressSession()

    assert first.loading_sticker != second.loading_sticker
    assert first.loading_sticker in (ANIMATED_STICKER_1, ANIMATED_STICKER_4)
    assert second.loading_sticker in (ANIMATED_STICKER_1, ANIMATED_STICKER_4)


def test_transfer_progress_edits_message_and_shows_sticker():
    class ProgressMessage:
        text = None

        async def edit_text(self, text):
            self.text = text

    message = ProgressMessage()
    session = ProgressSession()
    asyncio.run(
        progress_bar(
            50,
            100,
            "📥 Downloading media...",
            message,
            0,
            "video.mp4",
            "https://t.me/example/1",
            session,
        )
    )

    assert message.text is not None
    assert "💎 FILE DOWNLOADER" in message.text
    assert "📥 𝗗𝗢𝗪𝗡𝗟𝗢𝗔𝗗𝗜𝗡𝗚..." in message.text
    assert "50.0%" in message.text
    assert choose_progress_style(50, 5) in message.text
    assert "File  : video.mp4" in message.text
    assert "Size  :" in message.text
    assert "Speed :" in message.text
    assert "ETA   :" in message.text
    assert "🟢 Transfer Active" in message.text
    assert "Powered 💚 by ❤️ RK" in message.text


def test_transfer_progress_sends_one_real_telegram_sticker(monkeypatch, tmp_path):
    class StickerMessage:
        def __init__(self):
            self.deleted = False

        async def delete(self):
            self.deleted = True

    class ProgressMessage:
        def __init__(self):
            self.text = None
            self.sent_stickers = []
            self.sticker_messages = []

        async def edit_text(self, text):
            self.text = text

        async def reply_sticker(self, sticker):
            self.sent_stickers.append(sticker)
            sticker_message = StickerMessage()
            self.sticker_messages.append(sticker_message)
            return sticker_message

    message = ProgressMessage()
    session = ProgressSession()

    async def run_progress():
        await progress_bar(
            50, 100, "📥 Downloading media...", message, 0, "video.mp4", "", session
        )
        session.last_update = None
        await progress_bar(
            100, 100, "📥 Downloading media...", message, 0, "video.mp4", "", session
        )

    asyncio.run(run_progress())

    assert message.sent_stickers == [session.loading_sticker]
    assert message.sticker_messages[0].deleted


def test_loading_animation_shows_one_sticker_and_no_loop(monkeypatch):
    class StickerMessage:
        def __init__(self):
            self.deleted = False

        async def delete(self):
            self.deleted = True

    class ProgressMessage:
        def __init__(self):
            self.text = "📥 𝗗𝗢𝗪𝗡𝗟𝗢𝗔𝗗𝗜𝗡𝗚..."
            self.sent_stickers = []
            self.sticker_messages = []

        async def edit_text(self, text):
            self.text = text

        async def reply_sticker(self, sticker):
            self.sent_stickers.append(sticker)
            sticker_message = StickerMessage()
            self.sticker_messages.append(sticker_message)
            return sticker_message

    async def run_test():
        original_sleep = asyncio.sleep

        async def fast_loading_sleep(delay):
            await original_sleep(0.01 if delay == 3 else delay)

        monkeypatch.setattr(func_module.asyncio, "sleep", fast_loading_sleep)
        message = ProgressMessage()
        session = func_module.ProgressSession()
        session.current_text = message.text
        await start_loading_animation(message, session)
        assert message.sent_stickers == [session.loading_sticker]
        await asyncio.sleep(0.015)
        assert message.sent_stickers == [session.loading_sticker]
        await stop_loading_animation(session)

    asyncio.run(run_test())


def test_link_extraction_handles_missing_text_and_caption_links():
    class Message:
        text = None
        caption = "Video link: https://t.me/example/123"

    assert get_link(None) is False
    assert get_message_link(Message()) == "https://t.me/example/123"


def test_link_extraction_returns_false_for_empty_message():
    class Message:
        text = None
        caption = None

    assert get_message_link(Message()) is False


def test_custom_thumbnail_is_resized_and_reencoded(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert cv2.imwrite("123.jpg", np.full((600, 800, 3), 255, dtype=np.uint8))

    thumbnail = asyncio.run(screenshot("unused.mp4", 0, 123))
    try:
        image = cv2.imread(thumbnail)
        assert image.shape[0] <= 320
        assert image.shape[1] <= 320
        assert os.path.getsize(thumbnail) <= 200 * 1024
    finally:
        if thumbnail and os.path.exists(thumbnail):
            os.remove(thumbnail)


def test_video_thumbnail_uses_a_frame_and_skips_dark_intro(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calls = []

    class Process:
        returncode = 0

        async def communicate(self):
            return b"", b""

    async def fake_ffmpeg(*args, **kwargs):
        calls.append(args)
        brightness = 0 if len(calls) == 1 else 220
        frame = np.full((480, 640, 3), brightness, dtype=np.uint8)
        assert cv2.imwrite(args[-1], frame)
        return Process()

    monkeypatch.setattr(asyncio, "create_subprocess_exec", fake_ffmpeg)
    thumbnail = asyncio.run(screenshot("sample.mp4", 20, 456))
    try:
        assert thumbnail
        image = cv2.imread(thumbnail)
        assert image.shape[0] <= 320
        assert image.shape[1] <= 320
        assert len(calls) == 2
        assert calls[0][0] == "ffmpeg"
    finally:
        if thumbnail and os.path.exists(thumbnail):
            os.remove(thumbnail)
