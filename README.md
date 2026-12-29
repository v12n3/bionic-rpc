# Bionic Discord Rich Presence

Показывает в Discord, что запущен Bionic (LM Studio):

> **Playing Bionic**
> Vibe coding in Bionic · AI-assisted development
> Elapsed time: 12 мин

Скрипт в фоне опрашивает систему (процессы + окна WinAPI) раз в 15 секунд.
Если Bionic найден — обновляет presence в Discord Desktop (локальный IPC),
если закрыт — сбрасывает. Нагрузка минимальная: ~30–40 МБ RAM, CPU почти нулевой
(несколько миллисекунд на опрос раз в 15 с).

## Требования

- Discord **Desktop** (браузерный Discord не поддерживает RPC)
- Python 3.9+ (проверено на 3.14)

## Установка

```powershell
cd D:\AI\Projects\RPC
python -m pip install pypresence psutil
python bionic_rpc.py        # запуск из консоли (для теста)
```

> Если `pip` не найден в PATH — используйте `python -m pip`.

## Автозапуск (незаметно при входе в Windows)

Скрипт кладётся в папку Startup как ярлык на `pythonw.exe`
(без консольного окна):

1. `Win+R` → `shell:startup`
2. Создать ярлык:
   - Объект: `C:\Users\<user>\AppData\Local\Python\pythoncore-3.14-64\pythonw.exe`
   - аргумент: `"D:\AI\Projects\RPC\bionic_rpc.py"`

Или одной командой в PowerShell:

```powershell
$ws = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\Bionic RPC.lnk")
$lnk.TargetPath = "C:\Users\ivana\AppData\Local\Python\pythoncore-3.14-64\pythonw.exe"
$lnk.Arguments = '"D:\AI\Projects\RPC\bionic_rpc.py"'
$lnk.Save()
```

Так скрипт живёт с момента входа в систему, а presence появляется только
когда открыт Bionic — отдельный запуск «при открытии Bionic» не нужен.

## Имя приложения в Discord

Чтобы активность называлась «Playing **Bionic**» (а не «Playing Discord»):

1. https://discord.com/developers/applications → **New Application** → `Bionic`
2. Application ID → в `CLIENT_ID` в `bionic_rpc.py`

Кнопку под присутствием убрать: `BUTTON_URL = None`.

## Настройки

| Переменная                  | Что делает                        |
|-----------------------------|-----------------------------------|
| `CLIENT_ID`                 | ID Discord-приложения             |
| `POLL_INTERVAL`              | Частота проверки, сек (мин. 15)   |
| `DETAILS/STATE`              | Тексты presence                   |
| `BUTTON_*`                  | Кнопка под присутствием           |
| `PROCESS/WINDOW_MATCHES`     | Как распознавать Bionic            |