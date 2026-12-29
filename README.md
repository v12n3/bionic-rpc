# Bionic Discord Rich Presence

Показывает в Discord, что запущен Bionic (LM Studio):

> **Playing Bionic**
> Vibe coding in Bionic · AI-assisted development
> Elapsed time: 12 мин

Скрипт в фоне опрашивает систему (процессы + окна WinAPI). Если Bionic
найден — обновляет presence в Discord Desktop, если закрыт — сбрасывает.

## Требования

- Discord **Desktop** (браузерный Discord не поддерживает RPC)
- Python 3.9+

## Установка и запуск

```bash
pip install -r requirements.txt
python bionic_rpc.py
```

## Красивое имя приложения (опционально)

По умолчанию в `bionic_rpc.py` стоит `CLIENT_ID` Discord-приложения.
Чтобы активность называлась «Playing Bionic» (а не «Playing Discord»):

1. Откройте https://discord.com/developers/applications
2. **New Application** → назовите `Bionic`
3. Скопируйте **Application ID** и вставьте в `CLIENT_ID` в `bionic_rpc.py`

Кнопку под присутствием можно убрать: `BUTTON_URL = None`.

## Автостарт при включении компьютера

### Вариант 1: собрать .exe и добавить в Startup

```bash
pyinstaller --onefile --noconsole bionic_rpc.py
```

Затем `Win+R` → `shell:startup` и положите туда ярлык на `dist\bionic_rpc.exe`.
(С `--noconsole` окно консоли не появляется, но вывод логов тоже не виден.)

### Вариант 2: Планировщик задач (без .exe)

1. `Win+R` → `taskschd.msc` → Create Task
2. Триггер: **At log on**
3. Действие: `pythonw` с аргументом `"D:\AI\Projects\RPC\bionic_rpc.py"`
   (pythonw — без консоли)

## Настройки

Все в начале `bionic_rpc.py`:

| Переменная       | Что делает                        |
|------------------|-----------------------------------|
| `CLIENT_ID`      | ID Discord-приложения             |
| `POLL_INTERVAL`  | Частота проверки, сек (мин. 15)   |
| `DETAILS/STATE`  | Тексты presence                   |
| `BUTTON_*`       | Кнопка под присутствием           |
| `PROCESS/WINDOW_MATCHES` | Как распознавать Bionic     |