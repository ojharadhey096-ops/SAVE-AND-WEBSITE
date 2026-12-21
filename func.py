#safe_repo


import math
import json
import os
import random
import time
import re
import logging
import tempfile
import uuid
from pathlib import Path
from pyrogram import enums
from config import CHANNEL_ID, OWNER_ID 
from safe_repo.core import script

# Configure logging
logger = logging.getLogger(__name__)
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
import cv2
from pyrogram.errors import FloodWait, InviteHashInvalid, InviteHashExpired, UserAlreadyParticipant, UserNotParticipant
import asyncio, re, os, time



async def chk_user(message, user_id):
    return 0



async def gen_link(app,chat_id):
   link = await app.export_chat_invite_link(chat_id)
   return link

async def subscribe(app, message):
    return 0



async def get_seconds(time_string):
    def extract_value_and_unit(ts):
        value = ""
        unit = ""

        index = 0
        while index < len(ts) and ts[index].isdigit():
            value += ts[index]
            index += 1

        unit = ts[index:].lstrip()

        if value:
            value = int(value)

        return value, unit

    value, unit = extract_value_and_unit(time_string)

    if unit == 's':
        return value
    elif unit == 'min':
        return value * 60
    elif unit == 'hour':
        return value * 3600
    elif unit == 'day':
        return value * 86400
    elif unit == 'month':
        return value * 86400 * 30
    elif unit == 'year':
        return value * 86400 * 365
    else:
        return 0




PROGRESS_BAR = (
    "╔════════════════════════╗\n"
    "     💎 FILE DOWNLOADER\n"
    "╚════════════════════════╝\n\n"
    "{indicator} {status_action}\n\n"
    "{bar}\n"
    "          {percent}%\n\n"
    "╭─── 📊 LIVE TRANSFER\n"
    "│\n"
    "├ 📁 File  : {filename}\n"
    "├ 📦 Size  : {size_pair}\n"
    "├ ⚡ Speed : {speed}/s\n"
    "├ ⏳ ETA   : {eta}\n"
    "│\n"
    "╰── 🟢 Transfer Active\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "     💙 Powered 💚 by ❤️ RK"
)

ANIMATED_STICKER_1 = "CAACAgIAAxkBAAJWIGspJxJK6haOC_6NCq77CQxgj8c0AAIqAQACUomRIz_Z0LQz8_8SPQQ"
ANIMATED_STICKER_4 = "CAACAgIAAxkBAAJWKWspK1VTwa5w_FOI0akxRMj_F7TuAAKtDgACMpPwSLWp20i2z0xpPQQ"
LOADING_SEQUENCE = (ANIMATED_STICKER_1, "⏳", ANIMATED_STICKER_4, "🥳")
COMPLETION_EMOJI = "🎉"

PROGRESS_STICKERS = [
    "🎉", "🥳", "😎", "🤩", "😍", "😇", "🤖", "👻", "💀", "🎃",
    "💩", "🤡", "👽", "🐱", "🐼", "🦊", "🐸", "🐵", "🦄", "🐳",
    "🦋", "🌻", "🍀", "🍉", "🍕", "🍩", "⚽", "🏆", "🎯", "🎁",
    "💎", "🔥", "⚡", "🌈", "🚀", "🐶", "🤣", "🍔", "🫡", "🧸",
]

# Colourful gradient themes: (name, [gradient_filled..., empty])
THEME_STYLES = [
    ("🔵 Neon Blue",    ["🟦", "🟦", "🟦", "⬜"]),
    ("🔴 Fire Red",     ["🟥", "🟧", "🟨", "⬜"]),
    ("🟢 Matrix Green", ["🟩", "🟩", "⬜"]),
    ("🟡 Gold Premium", ["🟨", "🟧", "⬜"]),
    ("🟣 Purple Cyber", ["🟪", "🟪", "⬜"]),
    ("🌈 Rainbow",      ["🟥", "🟧", "🟨", "🟩", "🟦", "🟪", "⬜"]),
    ("💎 Crystal",     ["🩵", "🩵", "⬜"]),
    ("🩷 Pink Pop",    ["🩷", "🩷", "⬜"]),
    ("🟠 Sunset",      ["🟠", "🟡", "⬜"]),
    ("💚 Emerald",     ["💚", "🟢", "⬜"]),
    ("🤍 Cloud",       ["🤍", "🩶", "⬛"]),
    ("💜 Lavender",    ["💜", "🟣", "⬜"]),
]

# Animated spinner frames (rotates every update for a live feel)
SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

STATUS_STATES = [
    "📥 Downloading...",
    "📤 Uploading...",
    "🔄 Processing...",
    "🧩 Merging...",
    "🗜 Compressing...",
    "✅ Completed",
]

EXTRA_LINES = [
    # Shayari
    ("💖 Shayari", "Teri yaadon ka safar bhi kamaal hai,", "File download ho ya dil, dono slow hai."),
    ("💖 Shayari", "Aankhon mein sapne aur file mein speed,", "Dono ko ek saath chalaane ka hai need."),
    ("💖 Shayari", "Tera har message ek naya rang deta,", "Aur ye download ek naya dil jeet leta."),
    ("💖 Shayari", "Download ki raahon mein tere khayal,", "Har percent ek naya ehsaas deta hai."),
    ("💖 Shayari", "File ki tarah teri mohabbat bhi,", "Kabhi tez kabhi halki si beh rahi hai."),

    # Jokes
    ("😂 Joke", "Internet itna slow hai,", "Snail bhi aage nikal gaya."),
    ("😂 Joke", "Server ne bola \"kuch der aur\",", "Internet ne bola \"abhi aa raha hoon\"."),
    ("😂 Joke", "Ye download itna slow hai,", "Ki purana phone bhi jealous ho gaya."),
    ("😂 Joke", "Network ne mujhe block kar diya,", "Kaha \"zyada download kar raha hai tu\"."),
    ("😂 Joke", "Progress bar ne mujhse kaha,", "\"Boss, main to complete ho gaya, tu ruk kyun raha hai?\""),

    # Motivation
    ("🔥 Motivation", "Har percent progress success hai,", "Rukna mat, finish tak jao."),
    ("🔥 Motivation", "Har byte ek kadam hai,", "Finish line tumhara intezaar kar rahi hai."),
    ("🔥 Motivation", "Bas thoda aur sabr rakho,", "Jeet finish line ke baad milti hai."),
    ("🔥 Motivation", "Har challenge ek opportunity hai,", "Har download ek new beginning."),
    ("🔥 Motivation", "Speed kam hai par determination high,", "Ye journey success ki taraf le jaayegi."),

    # Funny
    ("😎 Funny", "File aa rahi hai boss,", "Bas network chai pe gaya hai."),
    ("😎 Funny", "Progress bar itna stylish hai,", "Aur upload itna slow hai."),
    ("😎 Funny", "Ye download ki speed dekh kar,", "Turtle ne bhi protest kar diya."),
    ("😎 Funny", "Server ne mujhe friend request bheji,", "Kaha \"download karne ka hai plan\"."),
    ("😎 Funny", "Progress bar ne selfie li,", "Kaha \"main to complete ho gaya, tu kab?\""),
    ("😎 Funny", "Ye upload ki speed dekh kar,", "Cheetah ne bhi training lene ka soch liya."),
    ("😎 Funny", "Network ne kaha \"ab bas kar\",", "Main ne kaha \"ek aur file bas\"."),
    ("😎 Funny", "Download complete hone ka wait,", "Jaise exam ka result ka intezar."),
    ("😎 Funny", "Ye progress bar itna cool hai,", "Ki AC ki zaroorat nahi padti."),
    ("😎 Funny", "File aa rahi hai slowly slowly,", "Jaise ki coffee shop mein line lagi ho."),
]


class ProgressSession:
    """Keep the visual style and sticker sequence unique to one transfer."""

    def __init__(self):
        self.style_index = random.randrange(len(THEME_STYLES))
        self.stickers = random.sample(PROGRESS_STICKERS, len(PROGRESS_STICKERS))
        self.sticker_index = 0
        self.last_update = None
        self.telegram_sticker_message = None
        self.telegram_sticker_attempted = False
        self.task_id = uuid.uuid4().hex
        self.user_id = None
        self.animation_task = None
        self.stop_event = asyncio.Event()
        self.animation_lock = asyncio.Lock()
        self.current_text = None
        self.current_indicator = "📥"
        self.temporary_sticker_message = None
        self.completed = False
        self.complete_on_progress = True
        self.completion_cleanup_task = None

    def next_sticker(self) -> str:
        if self.sticker_index >= len(self.stickers):
            previous = self.stickers[-1]
            self.stickers = random.sample(PROGRESS_STICKERS, len(PROGRESS_STICKERS))
            if self.stickers[0] == previous:
                self.stickers[0], self.stickers[1] = self.stickers[1], self.stickers[0]
            self.sticker_index = 0
        sticker = self.stickers[self.sticker_index]
        self.sticker_index += 1
        return sticker


def new_progress_session() -> ProgressSession:
    return ProgressSession()


class PremiumLoadingManager:
    """Keep one independent loading state for every user/task pair."""

    def __init__(self):
        self._sessions = {}

    def register(self, session):
        key = (session.user_id, session.task_id)
        self._sessions[key] = session

    def unregister(self, session):
        self._sessions.pop((session.user_id, session.task_id), None)

    def active_count(self, user_id):
        return sum(1 for key in self._sessions if key[0] == user_id)

    async def stop_all_for_user(self, user_id):
        sessions = [
            session
            for (session_user_id, _), session in self._sessions.items()
            if session_user_id == user_id
        ]
        await asyncio.gather(
            *(stop_loading_animation(session) for session in sessions),
            return_exceptions=True,
        )
        for session in sessions:
            self.unregister(session)


premium_loading_manager = PremiumLoadingManager()


def get_progress_sticker_file_id() -> str:
    config_path = Path(
        os.environ.get(
            "PROGRESS_STICKER_CONFIG",
            os.path.join("data", "progress_sticker.json"),
        )
    ).expanduser()
    try:
        settings = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return os.environ.get("PROGRESS_STICKER_FILE_ID", "").strip()
    if not isinstance(settings, dict):
        raise ValueError(f"Invalid progress sticker settings in {config_path}.")
    file_id = settings.get("file_id", "")
    if not isinstance(file_id, str):
        raise ValueError(f"Invalid sticker file_id in {config_path}.")
    return file_id.strip()


def set_progress_sticker_file_id(file_id: str | None) -> None:
    config_path = Path(
        os.environ.get(
            "PROGRESS_STICKER_CONFIG",
            os.path.join("data", "progress_sticker.json"),
        )
    ).expanduser()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=config_path.parent,
            prefix=f".{config_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as settings_file:
            temporary_path = settings_file.name
            json.dump({"file_id": file_id or ""}, settings_file)
            settings_file.flush()
            os.fsync(settings_file.fileno())
        os.replace(temporary_path, config_path)
    except OSError:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)
        raise


def choose_progress_style(percentage: float, style_index=None) -> str:
    """Build a progress bar using one of twelve per-transfer visual styles."""
    style_index = random.randrange(len(THEME_STYLES)) if style_index is None else style_index
    style = THEME_STYLES[style_index][1]
    segments = 10
    filled = int(round((min(max(percentage, 0), 100) / 100) * segments))
    # gradient fill colours (everything except the last = empty marker)
    fills = style[:-1]
    empty = style[-1]
    bar = ""
    for i in range(segments):
        if i < filled:
            bar += fills[min(i, len(fills) - 1)]
        else:
            bar += empty
    return bar


def choose_theme(style_index=None) -> str:
    if style_index is None:
        style_index = random.randrange(len(THEME_STYLES))
    return THEME_STYLES[style_index][0]


# Module-level spinner counter for animation between updates
_spinner_index = 0


def choose_spinner() -> str:
    global _spinner_index
    frame = SPINNER_FRAMES[_spinner_index % len(SPINNER_FRAMES)]
    _spinner_index += 1
    return frame


def choose_status(ud_type: str, percentage: float) -> str:
    normalized = ud_type.strip()
    if percentage >= 100:
        return "✅ Completed"
    if normalized:
        return normalized
    return random.choice(STATUS_STATES)


# Track used extra lines to avoid repeats
_used_extra_indices = set()

def choose_extra_text() -> tuple[str, str, str]:
    """Choose a random extra text (joke/shayari/motivation) without repeating."""
    global _used_extra_indices
    
    # If all have been used, reset the set
    if len(_used_extra_indices) >= len(EXTRA_LINES):
        _used_extra_indices.clear()
    
    # Get available indices that haven't been used
    available_indices = [i for i in range(len(EXTRA_LINES)) if i not in _used_extra_indices]
    
    # Pick a random one from available
    chosen_idx = random.choice(available_indices)
    _used_extra_indices.add(chosen_idx)
    
    label, line1, line2 = EXTRA_LINES[chosen_idx]
    return label, line1, line2


def clean_link(link: str) -> str:
    if not link:
        return "N/A"
    return link.strip()


def format_size_pair(current, total) -> str:
    """Format two actual byte values in one common unit when possible."""
    current_text = humanbytes(current)
    total_text = humanbytes(total)
    current_value, current_unit = current_text.rsplit(" ", 1)
    total_value, total_unit = total_text.rsplit(" ", 1)
    if current_unit == total_unit:
        current_value = current_value.rstrip("0").rstrip(".") or "0"
        total_value = total_value.rstrip("0").rstrip(".") or "0"
        return f"{current_value} / {total_value} {current_unit}"
    return f"{current_text} / {total_text}"


def format_eta(seconds) -> str:
    seconds = max(0, int(round(seconds)))
    if seconds < 60:
        return f"{seconds} Seconds"
    minutes, remaining_seconds = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes} Minutes {remaining_seconds} Seconds"
    hours, remaining_seconds = divmod(minutes, 60)
    return f"{hours} Hours {remaining_seconds} Minutes"


def _message_chat_id(message):
    chat = getattr(message, "chat", None)
    return getattr(chat, "id", None) or getattr(message, "chat_id", None)


def _message_id(message):
    return getattr(message, "id", None) or getattr(message, "message_id", None)


async def _edit_message_text(message, text):
    chat_id = _message_chat_id(message)
    message_id = _message_id(message)
    client = getattr(message, "_client", None)
    if client and hasattr(client, "edit_message_text"):
        await client.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
        )
        return
    get_bot = getattr(message, "get_bot", None)
    bot = get_bot() if callable(get_bot) else None
    if bot and hasattr(bot, "edit_message_text"):
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
        )
        return
    if hasattr(message, "edit_text"):
        await message.edit_text(text=text)
        return
    raise RuntimeError("The progress message does not support edit_message_text.")


async def _send_temporary_sticker(message, sticker_file_id):
    chat_id = _message_chat_id(message)
    client = getattr(message, "_client", None)
    if client and hasattr(client, "send_sticker"):
        return await client.send_sticker(
            chat_id=chat_id,
            sticker=sticker_file_id,
        )
    get_bot = getattr(message, "get_bot", None)
    bot = get_bot() if callable(get_bot) else None
    if bot and hasattr(bot, "send_sticker"):
        return await bot.send_sticker(
            chat_id=chat_id,
            sticker=sticker_file_id,
        )
    if hasattr(message, "reply_sticker"):
        return await message.reply_sticker(sticker_file_id)
    raise RuntimeError("The progress message does not support send_sticker.")


async def _delete_temporary_sticker(session):
    sticker_message = session.temporary_sticker_message
    if sticker_message is None:
        return
    client = getattr(sticker_message, "_client", None)
    chat_id = _message_chat_id(sticker_message)
    message_id = _message_id(sticker_message)
    try:
        if client and hasattr(client, "delete_messages"):
            await client.delete_messages(chat_id, [message_id])
            session.temporary_sticker_message = None
        elif hasattr(sticker_message, "delete"):
            await sticker_message.delete()
            session.temporary_sticker_message = None
        else:
            bot = getattr(sticker_message, "get_bot", lambda: None)()
            if bot and hasattr(bot, "delete_message"):
                await bot.delete_message(chat_id=chat_id, message_id=message_id)
                session.temporary_sticker_message = None
            else:
                raise RuntimeError("The temporary sticker cannot be deleted.")
    except FloodWait as error:
        await asyncio.sleep(error.value + 1)
        await _delete_temporary_sticker(session)
    except Exception:
        logger.exception("Could not delete the temporary progress sticker.")


async def _replace_indicator(session, indicator):
    if session.current_text is None:
        return
    current_indicator = session.current_indicator
    if current_indicator and current_indicator in session.current_text:
        updated_text = session.current_text.replace(
            current_indicator,
            indicator,
            1,
        )
    else:
        updated_text = session.current_text
    session.current_indicator = indicator
    session.current_text = updated_text


async def _show_temporary_sticker(message, session, sticker_file_id):
    await _delete_temporary_sticker(session)
    try:
        session.temporary_sticker_message = await _send_temporary_sticker(
            message,
            sticker_file_id,
        )
    except FloodWait as error:
        await asyncio.sleep(error.value + 1)
        session.temporary_sticker_message = await _send_temporary_sticker(
            message,
            sticker_file_id,
        )


async def _show_unicode_indicator(message, session, indicator):
    await _delete_temporary_sticker(session)
    if session.current_text is None:
        return
    await _replace_indicator(session, indicator)
    await _edit_message_text(message, session.current_text)


async def _loading_animation_loop(message, session):
    sequence_index = 1
    try:
        while not session.stop_event.is_set():
            await asyncio.sleep(3)
            if session.stop_event.is_set():
                break
            item = LOADING_SEQUENCE[sequence_index]
            sequence_index = (sequence_index + 1) % len(LOADING_SEQUENCE)
            try:
                if item in (ANIMATED_STICKER_1, ANIMATED_STICKER_4):
                    await _show_temporary_sticker(message, session, item)
                else:
                    await _show_unicode_indicator(message, session, item)
            except FloodWait as error:
                await asyncio.sleep(error.value + 1)
            except Exception:
                logger.exception("Premium loading animation step failed.")
    except asyncio.CancelledError:
        raise


async def start_loading_animation(message, session):
    """Start the fixed four-step loading animation for one task."""
    if session.completed:
        return
    session.user_id = _message_chat_id(message)
    premium_loading_manager.register(session)
    async with session.animation_lock:
        if session.completed or (
            session.animation_task is not None and not session.animation_task.done()
        ):
            return
        session.stop_event.clear()
        try:
            await _show_temporary_sticker(message, session, ANIMATED_STICKER_1)
        except Exception:
            logger.exception("Could not show the initial premium loading sticker.")
        session.animation_task = asyncio.create_task(
            _loading_animation_loop(message, session)
        )


async def stop_loading_animation(session):
    """Cancel one task animation and delete its temporary sticker."""
    session.stop_event.set()
    animation_task = session.animation_task
    session.animation_task = None
    if animation_task is not None and animation_task is not asyncio.current_task():
        animation_task.cancel()
        await asyncio.gather(animation_task, return_exceptions=True)
    await _delete_temporary_sticker(session)
    premium_loading_manager.unregister(session)


async def _remove_completion_indicator(message, session):
    await asyncio.sleep(3)
    try:
        current_text = await _get_current_message_text(message)
        if current_text and COMPLETION_EMOJI in current_text:
            await _edit_message_text(
                message,
                current_text.replace(COMPLETION_EMOJI, "", 1),
            )
            session.current_text = None
    except Exception:
        logger.exception("Could not remove the temporary completion indicator.")


async def _get_current_message_text(message):
    chat_id = _message_chat_id(message)
    message_id = _message_id(message)
    client = getattr(message, "_client", None)
    if client and hasattr(client, "get_messages"):
        current = await client.get_messages(chat_id, message_id)
        return getattr(current, "text", None) or getattr(current, "caption", None)
    get_bot = getattr(message, "get_bot", None)
    bot = get_bot() if callable(get_bot) else None
    if bot and hasattr(bot, "get_message"):
        current = await bot.get_message(chat_id, message_id)
        return getattr(current, "text", None) or getattr(current, "caption", None)
    return getattr(message, "text", None)


async def complete_loading_animation(message, session):
    """Stop one task animation and show the completion emoji for 3 seconds."""
    if session.completed:
        return
    session.completed = True
    await stop_loading_animation(session)
    try:
        if session.current_text:
            await _replace_indicator(session, COMPLETION_EMOJI)
            await _edit_message_text(message, session.current_text)
        else:
            session.current_text = f"{COMPLETION_EMOJI} Task completed"
            session.current_indicator = COMPLETION_EMOJI
            await _edit_message_text(message, session.current_text)
    except Exception:
        logger.exception("Could not show the task completion indicator.")
    if session.completion_cleanup_task is not None:
        session.completion_cleanup_task.cancel()
    session.completion_cleanup_task = asyncio.create_task(
        _remove_completion_indicator(message, session)
    )


async def progress_bar(current, total, *args):
    try:
        ud_type = args[0] if len(args) > 0 else "Processing..."
        message = args[1] if len(args) > 1 else None
        start = args[2] if len(args) > 2 else time.time()
        file_path = args[3] if len(args) > 3 else None
        source_link = args[4] if len(args) > 4 else None
        session = args[5] if len(args) > 5 else new_progress_session()

        if message is None:
            return

        now = time.time()
        if session.last_update is not None and now - session.last_update <= 1.0:
            return

        diff = now - start if start else 1
        percentage = 0 if total == 0 else min((current * 100) / total, 100)
        speed = 0 if diff == 0 else current / diff
        eta_seconds = 0 if speed == 0 else (total - current) / speed

        filename = os.path.basename(file_path) if file_path else "Unknown"
        bar = choose_progress_style(percentage, 5)
        status_action = (
            "𝗨𝗣𝗟𝗢𝗔𝗗𝗜𝗡𝗚..."
            if "Upload" in ud_type
            else "𝗣𝗥𝗢𝗖𝗘𝗦𝗦𝗜𝗡𝗚..."
            if "Processing" in ud_type
            else "𝗗𝗢𝗪𝗡𝗟𝗢𝗔𝗗𝗜𝗡𝗚..."
        )
        indicator = session.current_indicator or "📥"

        text = PROGRESS_BAR.format(
            indicator=indicator,
            status_action=status_action,
            filename=filename,
            bar=bar,
            percent=round(percentage, 1),
            size_pair=format_size_pair(current, total),
            speed=humanbytes(speed),
            eta=format_eta(eta_seconds),
        )

        session.current_text = text
        session.current_indicator = indicator
        await _edit_message_text(message, text)
        await start_loading_animation(message, session)
        session.last_update = now
        if percentage >= 100 and session.complete_on_progress:
            await complete_loading_animation(message, session)
    except Exception as e:
        logger.exception("Progress bar update failed: %s", e)


async def show_completion_ui(message, file_path, total_time, file_size):
    """Show completion UI after successful download/upload"""
    try:
        filename = os.path.basename(file_path) if file_path else "Unknown"
        completion_text = f"""
✅ **Download Complete**
📁 **Saved Successfully**

📄 **File:** `{filename}`
📦 **Size:** {humanbytes(file_size)}
⚡ **Total Time:** {convert(int(total_time))}
🎉 **Ready to Open**

By Radhey Kishan Ojha
📞 https://t.me/Radheyojha096

"""
        await message.edit_text(completion_text)
    except Exception as e:
        logger.error(f"Completion UI error: {e}")
        pass

def humanbytes(size):
    if not size:
        return "0 B"
    power = 2**10
    n = 0
    Dic_powerN = {0: ' ', 1: 'K', 2: 'M', 3: 'G', 4: 'T'}
    while size > power:
        size /= power
        n += 1
    return str(round(size, 2)) + " " + Dic_powerN[n] + 'B'

def TimeFormatter(milliseconds: int) -> str:
    seconds, milliseconds = divmod(int(milliseconds), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    tmp = ((str(days) + "d, ") if days else "") + \
        ((str(hours) + "h, ") if hours else "") + \
        ((str(minutes) + "m, ") if minutes else "") + \
        ((str(seconds) + "s, ") if seconds else "") + \
        ((str(milliseconds) + "ms, ") if milliseconds else "")
    return tmp[:-2] 



def convert(seconds):
    seconds = seconds % (24 * 3600)
    hour = seconds // 3600
    seconds %= 3600
    minutes = seconds // 60
    seconds %= 60      
    return "%d:%02d:%02d" % (hour, minutes, seconds)




async def userbot_join(userbot, invite_link):
    try:
        await userbot.join_chat(invite_link)
        return "Successfully joined the Channel"
    except UserAlreadyParticipant:
        return "User is already a participant."
    except (InviteHashInvalid, InviteHashExpired):
        return "Could not join. Maybe your link is expired or Invalid."
    except FloodWait:
        return "Too many requests, try again later."
    except Exception as e:
        print(e)
        return "Could not join, try joining manually."
    


def get_link(string):
    if not isinstance(string, str) or not string.strip():
        return False

    # Handles https://, http://, www., bare t.me, username.t.me, and tg:// / tg: deep links
    regex = r"(?i)\b((?:https?://|tg://|tg:|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:'\".,<>?«»“”‘’]))"
    url = re.findall(regex, string)
    try:
        link = [x[0] for x in url][0]
        if link:
            return link
        else:
            return False
    except Exception:
        return False


def get_message_link(message):
    """Extract a link from a message's text or media caption."""
    return get_link(
        getattr(message, "text", None) or getattr(message, "caption", None)
    )


def parse_telegram_link(link: str):
    """Parse ANY Telegram link into (chat_id, message_id, thread_id, is_story).

    Handles every official + commonly seen Telegram link format:

      Hosts:  t.me  telegram.me  telegram.dog  k.t.me  (and username.t.me)
      Schemes: https://  http://  tg://  tg:  (no scheme)
      Paths:
        - t.me/username/123               public chat message
        - t.me/c/123456789/123            private channel message
        - t.me/c/-100123456789/123        private channel message
        - t.me/c/-100123456789/TOPIC/123  supergroup topic/thread message
        - t.me/username/TOPIC/123         public supergroup topic message
        - t.me/username/123?thread=TOPIC  topic via query param
        - t.me/username/123?comment=456   comment under a post
        - t.me/b/botname/123              bot message via t.me/b/
        - t.me/username/s/123             story (public)
        - t.me/c/123456789/s/123          story (private channel)
        - username.t.me/123               alternate host form

    Returns (chat_id, message_id, thread_id, is_story). chat_id/message_id
    may be None when not determinable. thread_id is the topic id for threads.
    """
    if not link:
        return None, None, None, False

    # Strip any accidental text before "https://"
    https_pos = link.find("https://")
    if https_pos == -1:
        https_pos = link.find("http://")
    if https_pos > 0:
        link = link[https_pos:]
    elif https_pos == -1:
        # No scheme found; prepend https:// if it looks like a t.me link
        stripped = link.strip()
        if stripped.startswith("t.me/") or stripped.startswith("telegram.me/"):
            link = "https://" + stripped

    link = link.strip()

    # tg:// / tg: deep-link scheme -> normalise to https t.me
    if link.startswith("tg://"):
        link = "https://" + link[5:]
    elif link.startswith("tg:"):
        link = "https://" + link[3:]

    # Strip fragment, then split off query
    parsed = link.split("#")[0]
    query = ""
    if "?" in parsed:
        parsed, query = parsed.split("?", 1)

    # Remove scheme
    for prefix in ("https://", "http://"):
        if parsed.startswith(prefix):
            parsed = parsed[len(prefix):]
    parsed = parsed.replace("www.", "")

    # Strip known Telegram hosts (including username.t.me form)
    # Order matters: longest/specific first.
    hosts = (
        "telegram.dog/", "telegram.me/", "k.t.me/", "t.me/",
        ".t.me/",  # suffix form: username.t.me
    )
    path = parsed
    lowered = parsed.lower()
    if lowered.startswith(hosts[0]):
        path = parsed[len(hosts[0]):]
    elif lowered.startswith(hosts[1]):
        path = parsed[len(hosts[1]):]
    elif lowered.startswith(hosts[2]):
        path = parsed[len(hosts[2]):]
    elif lowered.startswith(hosts[3]):
        path = parsed[len(hosts[3]):]
    elif ".t.me/" in lowered:
        # username.t.me/...  -> keep username as chat, drop .t.me
        head, tail = parsed.split("/", 1)
        chat = head[:-5] if head.endswith(".t.me") else head
        path = chat + "/" + tail

    # tg://resolve?domain=NAME&post=ID  (deep link with post param)
    if path == "resolve":
        from urllib.parse import parse_qs
        qs = parse_qs(query if query else "")
        dom = qs.get("domain", [None])[0]
        post = qs.get("post", [None])[0]
        if dom and post and post.isdigit():
            return dom, int(post), None, False
        # fall through to generic handling if not a post link

    parts = [p for p in path.split("/") if p]

    # Story link: .../s/ID  (public or private)
    if len(parts) >= 2 and parts[-2] == "s":
        chat_parts = parts[:-2]
        chat = "/".join(chat_parts) if chat_parts else None
        try:
            story_id = int(parts[-1])
        except ValueError:
            return None, None, None, False
        return chat, story_id, None, True

    # t.me/b/botname/ID
    if parts and parts[0] == "b" and len(parts) >= 3:
        chat = parts[1]
        try:
            msg_id = int(parts[2])
        except ValueError:
            return None, None, None, False
        return chat, msg_id, None, False

    # t.me/c/CHANNEL/...  (private channel / supergroup)
    if parts and parts[0] == "c" and len(parts) >= 3:
        raw = parts[1]
        if raw.startswith("-100"):
            chat = int(raw)
        elif raw.lstrip("-").isdigit():
            chat = int("-100" + raw.lstrip("-"))
        else:
            chat = raw
        rest = parts[2:]
        return _resolve_thread_and_msg(chat, rest, query)

    # Public chat / supergroup: t.me/username/ID  or  /TOPIC/ID
    if len(parts) >= 2:
        chat = parts[0]
        rest = parts[1:]
        return _resolve_thread_and_msg(chat, rest, query)

    return None, None, None, False


def _resolve_thread_and_msg(chat, rest, query):
    """Resolve (chat, message_id, thread_id) from the path parts after chat."""
    thread_id = None

    if query:
        for kv in query.split("&"):
            if "=" not in kv:
                continue
            k, v = kv.split("=", 1)
            if k == "thread" and v.isdigit():
                thread_id = int(v)
            if k == "comment" and v.isdigit() and len(rest) == 1:
                return chat, int(v), thread_id, False

    if len(rest) == 1:
        try:
            return chat, int(rest[0]), thread_id, False
        except ValueError:
            return chat, None, thread_id, False

    if len(rest) >= 2:
        try:
            topic = int(rest[0])
            msg = int(rest[1])
            return chat, msg, topic, False
        except ValueError:
            try:
                return chat, int(rest[-1]), thread_id, False
            except ValueError:
                return chat, None, thread_id, False

    return chat, None, thread_id, False


def video_metadata(file):
    default_values = {'width': 1, 'height': 1, 'duration': 1}
    try:
        vcap = cv2.VideoCapture(file)
        if not vcap.isOpened():
            return default_values  # Return defaults if video cannot be opened

        width = round(vcap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = round(vcap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = vcap.get(cv2.CAP_PROP_FPS)
        frame_count = vcap.get(cv2.CAP_PROP_FRAME_COUNT)

        if fps <= 0:
            return default_values  # Return defaults if FPS value is zero or negative

        duration = round(frame_count / fps)
        if duration <= 0:
            return default_values  # Return defaults if duration is zero or negative

        vcap.release()
        return {'width': width, 'height': height, 'duration': duration}

    except Exception as e:
        print(f"Error in video_metadata: {e}")
        return default_values
    
def hhmmss(seconds):
    return time.strftime('%H:%M:%S',time.gmtime(seconds))

async def screenshot(video, duration, sender):
    custom_thumbnail = f'{sender}.jpg'
    if os.path.exists(custom_thumbnail):
        frame = cv2.imread(custom_thumbnail)
        if frame is not None:
            return _store_thumbnail_frame(frame)
        logger.warning("Saved thumbnail for user %s is not a readable image", sender)

    temporary_output = tempfile.NamedTemporaryFile(prefix="thumbnail_", suffix=".jpg", delete=False)
    thumbnail_path = temporary_output.name
    temporary_output.close()
    os.remove(thumbnail_path)

    best_frame = None
    best_brightness = -1
    last_error = ""
    try:
        length = max(0, float(duration or 0))
        timestamps = [length * fraction for fraction in (0.1, 0.35, 0.6, 0.85)]
        if length == 0:
            timestamps = [0, 1, 2, 3]
        for timestamp in timestamps:
            if os.path.exists(thumbnail_path):
                os.remove(thumbnail_path)
            process = await asyncio.create_subprocess_exec(
                "ffmpeg", "-ss", f"{timestamp:.3f}", "-i", video,
                "-frames:v", "1", "-vf",
                "scale=320:320:force_original_aspect_ratio=decrease",
                "-q:v", "4", "-y", thumbnail_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await process.communicate()
            last_error = stderr.decode(errors="replace").strip()
            if process.returncode != 0 or not os.path.isfile(thumbnail_path):
                continue
            frame = cv2.imread(thumbnail_path)
            if frame is None:
                continue
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            brightness = cv2.mean(gray)[0]
            if brightness > best_brightness:
                best_frame = frame
                best_brightness = brightness
            if brightness >= 12:
                break
    except FileNotFoundError:
        logger.warning("ffmpeg not available, skipping screenshot generation")
        return None
    except Exception:
        if thumbnail_path and os.path.exists(thumbnail_path):
            os.remove(thumbnail_path)
        raise

    if thumbnail_path and os.path.exists(thumbnail_path):
        os.remove(thumbnail_path)
    if best_frame is not None:
        return _store_thumbnail_frame(best_frame)

    logger.warning("Could not extract a video thumbnail: %s", last_error)
    return None


def _store_thumbnail_frame(frame):
    height, width = frame.shape[:2]
    if not width or not height:
        return None
    scale = min(320 / width, 320 / height, 1)
    if scale < 1:
        frame = cv2.resize(
            frame,
            (max(1, round(width * scale)), max(1, round(height * scale))),
            interpolation=cv2.INTER_AREA,
        )

    for quality in (85, 75, 65, 55, 45):
        success, encoded = cv2.imencode(
            ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality]
        )
        if success and len(encoded) <= 200 * 1024:
            output = tempfile.NamedTemporaryFile(prefix="thumbnail_", suffix=".jpg", delete=False)
            try:
                output.write(encoded.tobytes())
                return output.name
            finally:
                output.close()
    logger.warning("Could not encode a Telegram-sized thumbnail")
    return None
