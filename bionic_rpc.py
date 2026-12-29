"""
Discord Rich Presence для Bionic (LM Studio).

Показывает в Discord активность:
    Playing Bionic
    Vibe coding in Bionic
    Elapsed time: X мин

Как это работает: скрипт в фоне опрашивает систему, ищет запущенный
процесс/окно Bionic и, если Bionic найден, обновляет presence в
Discord Desktop (через локальный IPC-сокет). Если Bionic закрывается —
presence сбрасывается.

Требования:
  - Discord Desktop (не браузер) запущен
  - pip install pypresence psutil
"""

import ctypes
import sys
import time

# UTF-8 вывод логов в консоль Windows (иначе кириллица превращается в кракозябры)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import psutil
from pypresence import Presence

# ----------------------------------------------------------------------
# НАСТРОЙКИ
# ----------------------------------------------------------------------

# ID Discord-приложения. По умолчанию — приложение Discord ("Discord"),
# тогда активность показывается как "Playing Discord".
# Чтобы было "Playing Bionic": создайте приложение на
# https://discord.com/developers/applications, назовите его "Bionic"
# и впишите сюда его ID (Application ID).
CLIENT_ID = "1587403594209038361"  # TODO: замените на ID своего приложения

# Как часто опрашивать систему и обновлять presence (сек).
# Discord принимает не чаще одного обновления в ~15 секунд.
POLL_INTERVAL = 15

# По каким признакам искать Bionic (процесс и окно).
PROCESS_MATCHES = ("bionic",)
WINDOW_MATCHES = ("bionic",)

# Текст presence
DETAILS = "Vibe coding in Bionic"   # крупная строка под именем
STATE = "AI-assisted development"   # вторая строка
BUTTON_LABEL = "GitHub"             # кнопка под присутствием (None — без кнопки)
BUTTON_URL = "https://github.com/v12n3"

# Картинка presence (большая, слева). Discord берёт её из large_image,
# а не из иконки приложения на Developer Portal.
# Можно:
#   - URL картинки (https://...) — Discord тянет её напрямую
#   - ключ арт-ассета из Developer Portal → Rich Presence → Art Assets
LARGE_IMAGE = "https://raw.githubusercontent.com/v12n3/bionic-rpc/main/assets/bionic.jpg"
SMALL_IMAGE = ""  # маленькая картинка справа внизу (URL или ключ ассета)

# ----------------------------------------------------------------------


def process_running() -> bool:
    """Есть ли процесс с Bionic в имени."""
    for proc in psutil.process_iter(["name"]):
        try:
            name = (proc.info["name"] or "").lower()
        except psutil.Error:
            continue
        if any(m in name for m in PROCESS_MATCHES):
            return True
    return False


def window_running() -> bool:
    """Есть ли видимое окно с Bionic в заголовке (через WinAPI)."""
    user32 = ctypes.windll.user32
    result = False

    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    title_buf = ctypes.create_unicode_buffer(512)

    def callback(hwnd, _lparam):
        nonlocal result
        if result:
            return False
        # только видимые окна
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        user32.GetWindowTextW(hwnd, title_buf, 512)
        title = title_buf.value.lower()
        if any(m in title for m in WINDOW_MATCHES):
            result = True
            return False
        return True

    user32.EnumWindows(EnumWindowsProc(callback), 0)
    return result


def bionic_running() -> bool:
    return process_running() or window_running()


def connect(rpc: Presence) -> Presence:
    new_rpc = Presence(CLIENT_ID)
    new_rpc.connect()
    print("[RPC] Подключено к Discord")
    return new_rpc


def main() -> None:
    print("[RPC] Discord Rich Presence для Bionic запущен. Выход — Ctrl+C")
    rpc = None
    was_running = False
    started_at = None

    while True:
        try:
            running = bionic_running()

            if running and not was_running:
                print("[RPC] Bionic найден — обновляю presence")
                if rpc is None:
                    rpc = connect(Presence(CLIENT_ID))
                started_at = int(time.time())
                rpc.update(
                    details=DETAILS,
                    state=STATE,
                    start=started_at,
                    large_image=LARGE_IMAGE or None,
                    small_image=SMALL_IMAGE or None,
                    buttons=[{"label": BUTTON_LABEL, "url": BUTTON_URL}]
                    if BUTTON_URL else [],
                )
                was_running = True

            elif not running and was_running:
                print("[RPC] Bionic закрыт — сбрасываю presence")
                try:
                    rpc.clear()
                except Exception:
                    pass
                was_running = False

            elif running and rpc is not None:
                # периодический рефреш (иначе счётчик может пропасть)
                rpc.update(
                    details=DETAILS,
                    state=STATE,
                    start=started_at,
                    large_image=LARGE_IMAGE or None,
                    small_image=SMALL_IMAGE or None,
                    buttons=[{"label": BUTTON_LABEL, "url": BUTTON_URL}]
                    if BUTTON_URL else [],
                )

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[RPC] Ошибка: {e} — переподключаюсь...")
            was_running = False
            rpc = None
            try:
                rpc = connect(Presence(CLIENT_ID))
            except Exception as e2:
                print(f"[RPC] Не удалось подключиться: {e2}")

        time.sleep(POLL_INTERVAL)

    print("[RPC] Выход...")
    try:
        if rpc is not None:
            rpc.close()
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass