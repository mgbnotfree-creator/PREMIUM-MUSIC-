# ═══════════════════════════════════════════════════════════════
#                     .˚♬ MGB NOT FREE CODER .˚✦
#                    © 2026 MGB NOT FREE CODER
#     Live Background 4-Colour Auto-Change Engine (ALL Buttons)
#        Green ("success") -> Blue ("primary") -> Red ("danger") -> Default (Black)
# ═══════════════════════════════════════════════════════════════

import asyncio
from typing import Callable

from pyrogram.errors import FloodWait
from pyrogram.types import Message
from richgram import rich_edit

# Active auto-color tasks keyed by (chat_id, message_id)
_COLOR_TASKS: dict[tuple[int, int], asyncio.Task] = {}


def stop_color_cycle(chat_id: int, message_id: int) -> None:
    """Stop any running auto-color loop on this message."""
    task = _COLOR_TASKS.pop((chat_id, message_id), None)
    if task and not task.done():
        task.cancel()


def start_color_cycle(
    msg: Message,
    content_html: str,
    kb_factory: Callable[[int], str],
    *,
    interval: float = 4.0,
    cycles: int = 16,
    start_phase: int = 0,
) -> None:
    """
    Smoothly auto-rotate ALL buttons through all 4 Telegram colours live.
    - Runs in background without blocking commands.
    - Automatically stops if user clicks another button, deletes message, or finishes cycles.
    - Respects Telegram FloodWait cleanly.
    """
    if not msg or not getattr(msg, "chat", None):
        return

    key = (msg.chat.id, msg.id)
    stop_color_cycle(*key)

    async def _runner() -> None:
        phase = start_phase % 4
        try:
            for _ in range(cycles):
                await asyncio.sleep(interval)
                phase = (phase + 1) % 4
                try:
                    await rich_edit(msg, content_html + kb_factory(phase))
                except FloodWait as fw:
                    await asyncio.sleep(min(int(fw.value) + 1, 15))
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    if "MESSAGE_NOT_MODIFIED" in str(e):
                        continue
                    break
        except asyncio.CancelledError:
            pass
        finally:
            if _COLOR_TASKS.get(key) is asyncio.current_task():
                _COLOR_TASKS.pop(key, None)

    try:
        _COLOR_TASKS[key] = asyncio.create_task(_runner())
    except Exception:
        pass
