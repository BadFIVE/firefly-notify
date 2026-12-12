# Firefly Notify

A lightweight reminder app for Windows with floating fireflies over all windows.

![Screenshot](screenshot.png)

## Features

- 👻 Semi-transparent fireflies with animation and glow
- ⏰ Time-based reminders (one-time and daily)
- 🌙 Three themes (light, gray, black)
- 🌍 4 languages: English, Russian, German, Ukrainian
- 🔔 Global hotkeys
- 🎵 Customizable notification sound
- 📋 Open apps by clicking a firefly (Telegram, Mail, Calendar, custom .exe)
- 🖥️ Minimal CPU usage in idle mode

## Installation

### Option 1: Download the ready-to-use .exe
Go to [Releases](../../releases), download the latest `.zip` archive, extract it, and run `Fireflies_notify.exe`.

No Python installation required.

### Option 2: Run from source
Requires Python 3.12+.

```bash
git clone https://github.com/BadFIVE/firefly-notify.git
cd firefly-notify
pip install -r requirements.txt
python firefly_notify.py
```

## Usage

Launch the app - a blue icon will appear in the system tray.

Press Alt+F1 (or your custom hotkey) to open the add reminder window.

Enter the text, choose the time, repeat type, and the app to open.

At the scheduled time, a firefly will appear - click it to open the chosen app.

## Settings

Via the tray menu → Settings, you can change:

Interface language

Theme

Hotkey

Overlay resolution and FPS

Sound and volume

Auto-start with Windows

## Building from source

```bash
pip install pyinstaller
pyinstaller --onedir --noconsole --name Fireflies_notify --icon=icon.ico firefly_notify.py
The result will be in the dist/Fireflies_notify/ folder.
```

## License

MIT - use it as you wish.
