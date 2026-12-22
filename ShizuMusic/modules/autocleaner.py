# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

import asyncio
import os
import time

import config
from ShizuMusic import LOGGER

_MAX_AGE_SECONDS = 3600  # Remove cached downloads older than 1 hour
_INTERVAL_SECONDS = 900  # Sweep every 15 minutes
_started = False


async def _clean_loop() -> None:
    while True:
        try:
            dl_dir = getattr(config, "DOWNLOAD_DIR", "downloads")
            if os.path.isdir(dl_dir):
                now = time.time()
                removed = 0
                for root, _, files in os.walk(dl_dir):
                    for fn in files:
                        fp = os.path.join(root, fn)
                        try:
                            if now - os.path.getmtime(fp) > _MAX_AGE_SECONDS:
                                os.remove(fp)
                                removed += 1
                        except Exception:
                            pass
                if removed:
                    LOGGER.info(f"[AutoCleaner] Removed {removed} old file(s)")
        except Exception as e:
            LOGGER.warning(f"[AutoCleaner] Error: {e}")
        await asyncio.sleep(_INTERVAL_SECONDS)


def _start_autocleaner() -> None:
    global _started
    if _started:
        return
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(_clean_loop())
            _started = True
    except Exception:
        pass


_start_autocleaner()
