import ctypes
import ctypes.wintypes
import datetime
import json
import math
import os
import locale
import queue
import random
import subprocess
import sys
import threading
import webbrowser
from typing import ClassVar
import tkinter as tk
from tkinter import filedialog, ttk

import keyboard
import numpy as np
import pygame
import pystray
import win32api
import win32con
import win32gui
from PIL import Image, ImageDraw
from win11toast import toast

# ---------- PATHS ----------
def get_base_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
REMINDERS_FILE = os.path.join(BASE_DIR, "reminders.json")

# ---------- TRANSLATIONS ----------
LANGUAGES = {
    "ru": {"title": "Светлячки", "menu_add": "Добавить напоминание", "menu_list": "Мои напоминания", "menu_settings": "Настройки", "text_label": "Текст:", "paste": "Вставить", "hour": "Час:", "minute": "Мин:", "repeat": "Повторение:", "once": "Один раз", "daily": "Каждый день", "app": "Открыть:", "app_none": "Ничего", "app_tg": "Telegram", "app_mail": "Почта", "app_cal": "Календарь", "app_custom": "Своя программа", "browse": "Обзор", "theme": "Тема:", "theme_light": "Светлая", "theme_gray": "Серая", "theme_black": "Черная", "lang": "Язык:", "hotkey": "Хоткей:", "record": "Записать", "add_btn": "Добавить", "save_btn": "Сохранить", "status_added": "Добавлено: {}", "status_err": "Заполните поля!", "status_saved": "Сохранено", "status_exe_err": "Выберите .exe!", "autostart": "Запускать с Windows", "resolution": "Разрешение (ШxВ):", "tray_open": "Открыть полное меню", "tray_exit": "Выход", "tray_add": "Добавить напоминание", "tray_list": "Мои напоминания", "tray_settings": "Настройки", "sound": "Звук:", "sound_enable": "Включить звук", "sound_volume": "Громкость:", "sound_file": "Свой звук:", "sound_browse": "Выбрать файл", "sound_default": "По умолчанию", "no_reminders": "Нет напоминаний", "refresh": "Обновить", "restart_required": "Требуется перезапуск для полного изменения языка", "restart_required": "Требуется перезапуск для полного изменения языка", "edit_title": "Редактировать напоминание", "edit_btn": "Ред.", "delete_btn": "Удалить", "err_res_format": "Разрешение: формат ШxВ, напр. 1920x1080", "err_res_range": "Разрешение: 320x240 — 7680x4320", "err_fps_format": "FPS: введите целое число", "err_fps_range": "FPS: от 10 до 240", "err_res_screen": "Разрешение больше экрана ({screen_w}x{screen_h})"},
    "en": {"title": "Fireflies", "menu_add": "Add Reminder", "menu_list": "My Reminders", "menu_settings": "Settings", "text_label": "Text:", "paste": "Paste", "hour": "Hour:", "minute": "Min:", "repeat": "Repeat:", "once": "Once", "daily": "Daily", "app": "Open:", "app_none": "Nothing", "app_tg": "Telegram", "app_mail": "Mail", "app_cal": "Calendar", "app_custom": "Custom .exe", "browse": "Browse", "theme": "Theme:", "theme_light": "Light", "theme_gray": "Gray", "theme_black": "Black", "lang": "Language:", "hotkey": "Hotkey:", "record": "Record", "add_btn": "Add", "save_btn": "Save", "status_added": "Added: {}", "status_err": "Fill fields!", "status_saved": "Saved", "status_exe_err": "Select .exe!", "autostart": "Run with Windows", "resolution": "Resolution (WxH):", "tray_open": "Open Full Menu", "tray_exit": "Exit", "tray_add": "Add Reminder", "tray_list": "My Reminders", "tray_settings": "Settings", "sound": "Sound:", "sound_enable": "Enable Sound", "sound_volume": "Volume:", "sound_file": "Custom Sound:", "sound_browse": "Browse File", "sound_default": "Default", "no_reminders": "No reminders", "refresh": "Refresh", "restart_required": "Restart required for full language change", "restart_required": "Restart required for full language change", "edit_title": "Edit Reminder", "edit_btn": "Edit", "delete_btn": "Delete", "err_res_format": "Resolution: format WxH, e.g. 1920x1080", "err_res_range": "Resolution: 320x240 — 7680x4320", "err_fps_format": "FPS: enter an integer", "err_fps_range": "FPS: 10 to 240", "err_res_screen": "Resolution exceeds screen size ({screen_w}x{screen_h})"},
    "de": {"title": "Glühwürmchen", "menu_add": "Erinnerung hinzufügen", "menu_list": "Meine Erinnerungen", "menu_settings": "Einstellungen", "text_label": "Text:", "paste": "Einfügen", "hour": "Std:", "minute": "Min:", "repeat": "Wiederholen:", "once": "Einmal", "daily": "Täglich", "app": "Öffnen:", "app_none": "Nichts", "app_tg": "Telegram", "app_mail": "Mail", "app_cal": "Kalender", "app_custom": "Eigene .exe", "browse": "Durchsuchen", "theme": "Thema:", "theme_light": "Hell", "theme_gray": "Grau", "theme_black": "Schwarz", "lang": "Sprache:", "hotkey": "Hotkey:", "record": "Aufnehmen", "add_btn": "Hinzufügen", "save_btn": "Speichern", "status_added": "Hinzugefügt: {}", "status_err": "Felder ausfüllen!", "status_saved": "Gespeichert", "status_exe_err": "Wählen Sie .exe!", "autostart": "Mit Windows starten", "resolution": "Auflösung (BxH):", "tray_open": "Volles Menü öffnen", "tray_exit": "Beenden", "tray_add": "Erinnerung hinzufügen", "tray_list": "Meine Erinnerungen", "tray_settings": "Einstellungen", "sound": "Ton:", "sound_enable": "Ton einschalten", "sound_volume": "Lautstärke:", "sound_file": "Eigener Ton:", "sound_browse": "Datei wählen", "sound_default": "Standard", "no_reminders": "Keine Erinnerungen", "refresh": "Aktualisieren", "restart_required": "Neustart für vollständige Sprachänderung erforderlich", "restart_required": "Neustart für vollständige Sprachänderung erforderlich", "edit_title": "Erinnerung bearbeiten", "edit_btn": "Bearb.", "delete_btn": "Löschen", "err_res_format": "Auflösung: Format BxH, z. B. 1920x1080", "err_res_range": "Auflösung: 320x240 — 7680x4320", "err_fps_format": "FPS: ganze Zahl eingeben", "err_fps_range": "FPS: 10 bis 240", "err_res_screen": "Auflösung überschreitet Bildschirmgröße ({screen_w}x{screen_h})"},
    "uk": {"title": "Світлячки", "menu_add": "Додати нагадування", "menu_list": "Мої нагадування", "menu_settings": "Налаштування", "text_label": "Текст:", "paste": "Вставити", "hour": "Год:", "minute": "Хв:", "repeat": "Повторення:", "once": "Один раз", "daily": "Щодня", "app": "Відкрити:", "app_none": "Нічого", "app_tg": "Telegram", "app_mail": "Пошта", "app_cal": "Календар", "app_custom": "Своя програма", "browse": "Огляд", "theme": "Тема:", "theme_light": "Світла", "theme_gray": "Сіра", "theme_black": "Чорна", "lang": "Мова:", "hotkey": "Гаряча клавіша:", "record": "Записати", "add_btn": "Додати", "save_btn": "Зберегти", "status_added": "Додано: {}", "status_err": "Заповніть поля!", "status_saved": "Збережено", "status_exe_err": "Виберіть .exe!", "autostart": "Запускати з Windows", "resolution": "Роздільна здатність (ШxВ):", "tray_open": "Відкрити повне меню", "tray_exit": "Вихід", "tray_add": "Додати нагадування", "tray_list": "Мої нагадування", "tray_settings": "Налаштування", "sound": "Звук:", "sound_enable": "Увімкнути звук", "sound_volume": "Гучність:", "sound_file": "Свій звук:", "sound_browse": "Вибрати файл", "sound_default": "За замовчуванням", "no_reminders": "Немає нагадувань", "refresh": "Оновити", "restart_required": "Потрібен перезапуск для повної зміни мови", "restart_required": "Потрібен перезапуск для повної зміни мови", "edit_title": "Редагувати нагадування", "edit_btn": "Ред.", "delete_btn": "Видалити", "err_res_format": "Роздільна здатність: формат ШxВ, напр. 1920x1080", "err_res_range": "Роздільна здатність: 320x240 — 7680x4320", "err_fps_format": "FPS: введіть ціле число", "err_fps_range": "FPS: від 10 до 240", "err_res_screen": "Роздільна здатність перевищує розмір екрана ({screen_w}x{screen_h})"}
}

def detect_system_language():
    """Определяет язык системы и возвращает ключ из LANGUAGES."""
    try:
        lang_code = locale.getdefaultlocale()[0] or ""
    except Exception:
        lang_code = ""

    lang_code = lang_code.lower()
    if lang_code.startswith("ru"):
        return "ru"
    if lang_code.startswith("de"):
        return "de"
    if lang_code.startswith("uk"):
        return "uk"
    return "en"  # fallback для всех остальных

DEFAULT_SETTINGS = {"theme": "light", "lang": detect_system_language(), "hotkey": "alt+f1", "width": 1920, "height": 1080, "fps": 60, "sound_enabled": True, "sound_volume": 0.5, "custom_sound": ""}

menu_open = False
add_window_open = False
list_window_open = False
settings_window_open = False
gui_queue = queue.Queue()
MAX_FIREFLIES = 8
FIREFLY_RADIUS = 16
GLOW_RADIUS = 80
FONT_SIZE = 14
SS = 4
TEXT_COLOR = (255, 255, 255)
MAGIC_COLORS = [(100, 255, 255), (100, 255, 150), (180, 100, 255), (255, 220, 100), (255, 100, 180), (255, 120, 50), (50, 150, 255), (200, 255, 100)]

_WS_EX_LAYERED = 0x00080000
_WS_EX_TRANSPARENT = 0x00000020

class _BLENDFUNCTION(ctypes.Structure):
    _fields_ = [("BlendOp", ctypes.c_byte), ("BlendFlags", ctypes.c_byte), ("SourceConstantAlpha", ctypes.c_byte), ("AlphaFormat", ctypes.c_byte)]

# --- LOADING ---
def cleanup_old_mei_folders():
    """Удаляет мусор от прошлых запусков --onefile (папки _MEI* старше 10 минут)."""
    try:
        import glob, shutil, tempfile
        current = getattr(sys, '_MEIPASS', None)
        now = datetime.datetime.now().timestamp()
        for d in glob.glob(os.path.join(tempfile.gettempdir(), '_MEI*')):
            if current and os.path.normpath(d) == os.path.normpath(current):
                continue  # не трогаем папку текущего процесса
            try:
                if now - os.path.getmtime(d) > 600:  # старше 10 минут
                    shutil.rmtree(d, ignore_errors=True)
            except Exception:
                pass
    except Exception:
        pass

def load_settings():
    if not os.path.exists(SETTINGS_FILE): return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            for k, v in DEFAULT_SETTINGS.items():
                if k not in data: data[k] = v
            return data
    except Exception:
        return DEFAULT_SETTINGS.copy()

def save_settings_file(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f: json.dump(settings, f, ensure_ascii=False, indent=2)

def load_reminders():
    if not os.path.exists(REMINDERS_FILE): return []
    try:
        with open(REMINDERS_FILE, "r", encoding="utf-8") as f: return json.load(f)
    except Exception:
        return []

def save_reminders(reminders_list):
    with open(REMINDERS_FILE, "w", encoding="utf-8") as f: json.dump(reminders_list, f, ensure_ascii=False, indent=2)

# --- SOUND GENERATION ---
def generate_default_sound():
    sample_rate = 44100
    duration = 3.0 # Длительный звук
    t = np.linspace(0, duration, int(sample_rate * duration), False)

    # Основной низкий гул (магия)
    base_freq = 220.0
    wave = np.sin(2 * np.pi * base_freq * t) * 0.2

    # Высокий перелив (сияние)
    shimmer = np.sin(2 * np.pi * (base_freq * 2.5) * t) * 0.1
    # Модуляция перелива (мерцание)
    shimmer *= (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t))
    wave += shimmer

    # Плавное появление и затухание (огибающая)
    envelope = np.sin(np.pi * t / duration) ** 2
    wave = wave * envelope

    # Конвертируем в 16-битный формат
    wave_int16 = (wave * 32767).astype(np.int16)
    stereo_wave = np.column_stack((wave_int16, wave_int16))
    return pygame.sndarray.make_sound(stereo_wave)

# --- CLASSES ---
class Spark:
    _cache: ClassVar[dict] = {}
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angle = random.uniform(0, math.tau)
        speed = random.uniform(0.3, 1.8)
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.life = 1.0
        self.decay = random.uniform(0.02, 0.04)
        self.color = color
        self.size = random.uniform(1.5, 2.5)
    def update(self):
        self.x += self.vx; self.y += self.vy; self.vx *= 0.95; self.vy *= 0.95; self.life -= self.decay
    def draw(self, surface):
        if self.life > 0:
            alpha_bin = int(self.life * 9)
            cache_key = (self.color, alpha_bin)
            if cache_key not in Spark._cache:
                r = int(2.5 * SS)
                surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                exact_size = int(self.size * SS)
                alpha_val = int(255 * (alpha_bin / 9))
                pygame.draw.circle(surf, (*self.color, alpha_val), (r, r), exact_size)
                surf = pygame.transform.smoothscale(surf, (int(2.5 * 2), int(2.5 * 2)))
                Spark._cache[cache_key] = surf
            spark_surf = Spark._cache[cache_key]
            surface.blit(spark_surf, (int(self.x - spark_surf.get_width() / 2), int(self.y - spark_surf.get_height() / 2)))

class Firefly:
    def __init__(self, x, y, message, app_target):
        self.x, self.y, self.message, self.app_target = x, y, message, app_target
        self.vx, self.vy = random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5)
        self.phase, self.glow_pulse = random.uniform(0, math.tau), random.uniform(0, math.tau)
        self.color = random.choice(MAGIC_COLORS)
        self.sparks = []
        self.cached_core = self._render_core()
        self.glow_cache = self._render_glow_cache()
        self.cache_index = 0
        self.cap_rect = pygame.Rect(0, 0, 0, 0)
    def _render_core(self):
        r = FIREFLY_RADIUS
        surf_ss = pygame.Surface((r * 3 * SS, r * 3 * SS), pygame.SRCALPHA)
        center = (int(r * 1.5 * SS), int(r * 1.5 * SS))
        r_ss = r * SS
        for i in range(r_ss, 0, -1):
            p = i / r_ss
            offset_x, offset_y = -int(r_ss * 0.15 * p), -int(r_ss * 0.15 * p)
            c_r = min(255, self.color[0] + int(100 * (1 - p)**2)); c_g = min(255, self.color[1] + int(100 * (1 - p)**2)); c_b = min(255, self.color[2] + int(100 * (1 - p)**2))
            pygame.draw.circle(surf_ss, (c_r, c_g, c_b, int(255 * (1 - p**2))), (center[0] + offset_x, center[1] + offset_y), i)
        return pygame.transform.smoothscale(surf_ss, (r * 3, r * 3))
    def _render_glow_cache(self):
        cache = []
        for frame in range(10):
            pulse = frame / 9.0
            max_r = int(GLOW_RADIUS * 1.3)
            surf = pygame.Surface((max_r * 2, max_r * 2), pygame.SRCALPHA)
            outer_glow_r = int(GLOW_RADIUS * 1.2 * (0.9 + 0.1 * pulse))
            for i in range(15, 0, -1):
                rad = int(outer_glow_r * (i / 15))
                alpha = int(10 * (1 - (i / 15))**2)
                if alpha > 0: pygame.draw.circle(surf, (*self.color, alpha), (max_r, max_r), rad)
            inner_glow_r = int(GLOW_RADIUS * 0.7 * (0.8 + 0.2 * pulse))
            for i in range(15, 0, -1):
                rad = int(inner_glow_r * (i / 15))
                alpha = int(30 * (1 - (i / 15))**2)
                if alpha > 0: pygame.draw.circle(surf, (*self.color, alpha), (max_r, max_r), rad)
            cache.append(surf)
        return cache
    def update(self, dt, w, h, sound_obj, sound_enabled):
        self.vx += random.uniform(-0.05, 0.05); self.vy += random.uniform(-0.05, 0.05)
        speed = math.hypot(self.vx, self.vy)
        if speed > 2.0: self.vx, self.vy = self.vx / speed * 2.0, self.vy / speed * 2.0
        self.phase += 0.05
        self.x += (self.vx + math.cos(self.phase) * 0.3) * dt * 60; self.y += (self.vy + math.sin(self.phase * 1.3) * 0.3) * dt * 60
        margin = GLOW_RADIUS + 5
        if self.x < margin: self.x, self.vx = margin, abs(self.vx)
        elif self.x > w - margin: self.x, self.vx = w - margin, -abs(self.vx)
        if self.y < margin: self.y, self.vy = margin, abs(self.vy)
        elif self.y > h - margin: self.y, self.vy = h - margin, -abs(self.vy)
        self.glow_pulse += 0.04
        pulse = 0.5 + 0.5 * math.sin(self.glow_pulse)
        self.cache_index = int(pulse * 9.99)
        if random.random() < 0.3: self.sparks.append(Spark(self.x, self.y, self.color))
        for spark in self.sparks[:]:
            spark.update()
            if spark.life <= 0: self.sparks.remove(spark)

        # Звук (только один раз при появлении)
        if sound_enabled and sound_obj and not hasattr(self, '_sound_played'):
            sound_obj.play()
            self._sound_played = True

    def contains(self, mx, my):
        return math.hypot(mx - self.x, my - self.y) <= GLOW_RADIUS or self.cap_rect.collidepoint(mx, my)
    def draw(self, surface):
        glow_surf = self.glow_cache[self.cache_index]
        surface.blit(glow_surf, (self.x - glow_surf.get_width() / 2, self.y - glow_surf.get_height() / 2))
        for spark in self.sparks: spark.draw(surface)
        surface.blit(self.cached_core, (self.x - self.cached_core.get_width() / 2, self.y - self.cached_core.get_height() / 2))
    def draw_ui(self, surface, font):
        text_surf = font.render(self.message, True, TEXT_COLOR); text_rect = text_surf.get_rect()
        cap_w, cap_h = text_rect.width + 24, text_rect.height + 12
        cap_x, cap_y = int(self.x - cap_w / 2), int(self.y + FIREFLY_RADIUS + 8)
        self.cap_rect = pygame.Rect(cap_x, cap_y, cap_w, cap_h)
        cap_surf = pygame.Surface((cap_w, cap_h), pygame.SRCALPHA)
        pygame.draw.rect(cap_surf, (20, 20, 30, 255), (0, 0, cap_w, cap_h), border_radius=8)
        pygame.draw.rect(cap_surf, (*self.color, 180), (0, 0, cap_w, cap_h), width=1, border_radius=8)
        surface.blit(cap_surf, (cap_x, cap_y))
        surface.blit(text_surf, (cap_x + 12, cap_y + 6))

# --- FUNCTIONS & UI ---
def open_app(message: str, app_target: str):
    if app_target == "telegram": webbrowser.open("tg://")
    elif app_target == "mail": webbrowser.open("outlookmail:")
    elif app_target == "calendar": webbrowser.open("outlookcal:")
    elif app_target != "none":
        try: subprocess.Popen([app_target])
        except Exception: pass

def show_windows_notification(message: str, app_target: str):
    toast("Firefly", message, on_click=lambda args: open_app(message, app_target))

def get_theme_colors(theme_code):
    if theme_code == "gray": return "#2b2b2b", "white"
    elif theme_code == "black": return "black", "#00ffcc"
    return "#f0f0f0", "black"

def apply_theme_to_window(win, bg, fg):
    win.configure(bg=bg)
    for child in win.winfo_children():
        try:
            if isinstance(child, (ttk.Frame, ttk.Label)):
                child.configure(background=bg) # type: ignore
                if isinstance(child, ttk.Label):
                    child.configure(foreground=fg) # type: ignore
        except Exception: # noqa: S110
            pass

def capture_hotkey(event):
    keys = []
    if event.state & 0x4: keys.append("ctrl")
    if event.state & 0x1: keys.append("shift")
    if event.state & 0x20000: keys.append("alt")

    keycode = event.keycode

    # Маппинг keycode → имя клавиши (Windows)
    letter_map = {
        65: 'a', 66: 'b', 67: 'c', 68: 'd', 69: 'e', 70: 'f',
        71: 'g', 72: 'h', 73: 'i', 74: 'j', 75: 'k', 76: 'l',
        77: 'm', 78: 'n', 79: 'o', 80: 'p', 81: 'q', 82: 'r',
        83: 's', 84: 't', 85: 'u', 86: 'v', 87: 'w', 88: 'x',
        89: 'y', 90: 'z'
    }
    number_map = {
        48: '0', 49: '1', 50: '2', 51: '3', 52: '4',
        53: '5', 54: '6', 55: '7', 56: '8', 57: '9'
    }
    fkey_map = {
        112: 'f1', 113: 'f2', 114: 'f3', 115: 'f4', 116: 'f5',
        117: 'f6', 118: 'f7', 119: 'f8', 120: 'f9', 121: 'f10',
        122: 'f11', 123: 'f12'
    }

    # Игнорируем сами модификаторы (Shift/Ctrl/Alt)
    if keycode in (16, 17, 18, 160, 161, 162, 163, 164, 165):
        return

    key = None
    if keycode in letter_map:
        key = letter_map[keycode]
    elif keycode in number_map:
        key = number_map[keycode]
    elif keycode in fkey_map:
        key = fkey_map[keycode]
    else:
        key = event.keysym.lower()

    if key == "escape":
        key = ""
    if key:
        keys.append(key)

    hotkey_str = "+".join([k for k in keys if k])
    if hotkey_str:
        event.widget.delete(0, tk.END)
        event.widget.insert(0, hotkey_str)
        return "break"  # ← важно! блокирует системную обработку Alt+буква

def center_window(win, width, height):
    # Сначала устанавливаем размер
    win.geometry(f'{width}x{height}')

    # Даем tkinter время отрисовать окно (это важно!)
    win.update_idletasks()

    # Теперь вычисляем центр
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)

    # Применяем координаты
    win.geometry(f'+{x}+{y}')

def open_add_reminder(cfg, L, edit_index=None):
    global add_window_open
    if add_window_open: return
    add_window_open = True
    bg, fg = get_theme_colors(cfg["theme"])
    win = tk.Toplevel()
    win.title(L["menu_add"] if edit_index is None else L["edit_title"])
    win.attributes("-topmost", True)
    center_window(win, 350, 480)

    custom_exe_path = tk.StringVar(value="")

    if edit_index is not None:
        rem = load_reminders()[edit_index]
        current_text, current_time = rem.get("text", ""), rem.get("time", "12:00")
        current_repeat, current_app = rem.get("repeat", "once"), rem.get("app", "none")
    else:
        current_text, current_time = "", datetime.datetime.now().strftime("%H:%M")
        current_repeat, current_app = "once", "none"

    def browse_exe():
        fp = filedialog.askopenfilename(title=L["browse"], filetypes=[("Executable files", "*.exe")])
        if fp: custom_exe_path.set(fp); combo_app.set(L["app_custom"])

    ttk.Label(win, text=L["text_label"]).pack(pady=5)
    frame = ttk.Frame(win); frame.pack(pady=5, padx=20, fill=tk.X)
    entry_text = ttk.Entry(frame, width=25); entry_text.insert(0, current_text); entry_text.pack(side=tk.LEFT, expand=True, fill=tk.X)
    ttk.Button(frame, text=L["paste"], command=lambda: entry_text.insert(tk.END, win.clipboard_get()), width=10).pack(side=tk.RIGHT, padx=5)

    time_frame = ttk.Frame(win); time_frame.pack(pady=10)
    ttk.Label(time_frame, text=L["hour"]).pack(side=tk.LEFT, padx=5)
    combo_hour = ttk.Combobox(time_frame, values=[f"{i:02d}" for i in range(24)], width=3, state="readonly"); combo_hour.set(current_time.split(":")[0]); combo_hour.pack(side=tk.LEFT)
    ttk.Label(time_frame, text=":").pack(side=tk.LEFT)
    ttk.Label(time_frame, text=L["minute"]).pack(side=tk.LEFT, padx=5)
    combo_minute = ttk.Combobox(time_frame, values=[f"{i:02d}" for i in range(60)], width=3, state="readonly"); combo_minute.set(current_time.split(":")[1]); combo_minute.pack(side=tk.LEFT)

    ttk.Label(win, text=L["repeat"]).pack(pady=5)
    combo_repeat = ttk.Combobox(win, values=[L["once"], L["daily"]], width=20, state="readonly"); combo_repeat.set(L["once"] if current_repeat == "once" else L["daily"]); combo_repeat.pack(pady=5)

    ttk.Label(win, text=L["app"]).pack(pady=5)
    app_frame = ttk.Frame(win); app_frame.pack(fill=tk.X, padx=20)
    apps_list = [L["app_none"], L["app_tg"], L["app_mail"], L["app_cal"], L["app_custom"]]
    combo_app = ttk.Combobox(app_frame, values=apps_list, width=15, state="readonly")
    if current_app == "telegram": combo_app.set(L["app_tg"])
    elif current_app == "mail": combo_app.set(L["app_mail"])
    elif current_app == "calendar": combo_app.set(L["app_cal"])
    elif current_app != "none": combo_app.set(L["app_custom"]); custom_exe_path.set(current_app)
    else: combo_app.set(L["app_none"])
    combo_app.pack(side=tk.LEFT, expand=True, fill=tk.X)
    ttk.Button(app_frame, text="...", command=browse_exe, width=3).pack(side=tk.RIGHT, padx=5)

    status_lbl = ttk.Label(win, text="", foreground="green"); status_lbl.pack(pady=10)

    def save():
        global add_window_open
        text, hour, minute = entry_text.get(), combo_hour.get(), combo_minute.get()
        if not text: status_lbl.config(text=L["status_err"], foreground="red"); return
        app_choice = combo_app.get()
        if app_choice == L["app_tg"]: app_target = "telegram"
        elif app_choice == L["app_mail"]: app_target = "mail"
        elif app_choice == L["app_cal"]: app_target = "calendar"
        elif app_choice == L["app_custom"]:
            if not custom_exe_path.get(): status_lbl.config(text=L["status_exe_err"], foreground="red"); return
            app_target = custom_exe_path.get()
        else: app_target = "none"

        repeat_val = "once" if combo_repeat.get() == L["once"] else "daily"
        data = load_reminders()
        new_rem = {"text": text, "time": f"{hour}:{minute}", "repeat": repeat_val, "app": app_target}

        if edit_index is not None: data[edit_index] = new_rem
        else: data.append(new_rem)

        save_reminders(data); gui_queue.put("reload")
        status_lbl.config(text=L["status_added"].format(text))
        if edit_index is not None:
            win.destroy()
            add_window_open = False

    ttk.Button(win, text=L["add_btn"] if edit_index is None else L["save_btn"], command=save).pack(pady=10)
    def on_close_add():
        global add_window_open
        add_window_open = False
        win.destroy()
    win.protocol("WM_DELETE_WINDOW", on_close_add)
    apply_theme_to_window(win, bg, fg)

def open_reminder_manager(cfg, L):
    global list_window_open
    if list_window_open: return
    list_window_open = True
    bg, fg = get_theme_colors(cfg["theme"])
    win = tk.Toplevel()
    win.title(L["menu_list"])
    win.attributes("-topmost", True)
    center_window(win, 450, 400)

    def refresh_list():
        for widget in list_frame.winfo_children(): widget.destroy()
        reminders = load_reminders()
        if not reminders:
            ttk.Label(list_frame, text=L["no_reminders"]).pack()
            return
        for i, rem in enumerate(reminders):
            frame = ttk.Frame(list_frame); frame.pack(fill=tk.X, pady=2)
            text = f"{rem.get('time')} | {rem.get('text')} ({rem.get('repeat')})"
            ttk.Label(frame, text=text).pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
            def edit_rem(idx=i):
                global list_window_open
                list_window_open = False
                win.destroy()
                open_add_reminder(cfg, L, edit_index=idx)
            def delete_rem(idx=i):
                data = load_reminders(); data.pop(idx); save_reminders(data)
                gui_queue.put("reload"); refresh_list()
            ttk.Button(frame, text=L["edit_btn"], command=edit_rem, width=5).pack(side=tk.RIGHT, padx=2)
            ttk.Button(frame, text=L["delete_btn"], command=delete_rem, width=8).pack(side=tk.RIGHT, padx=2)

    list_frame = ttk.Frame(win); list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    refresh_list()
    ttk.Button(win, text=L["refresh"], command=refresh_list).pack(pady=10)
    def on_close_list():
        global list_window_open
        list_window_open = False
        win.destroy()
    win.protocol("WM_DELETE_WINDOW", on_close_list)

    apply_theme_to_window(win, bg, fg)

def open_settings_window(cfg, L):
    global settings_window_open
    if settings_window_open: return
    settings_window_open = True
    bg, fg = get_theme_colors(cfg["theme"])
    win = tk.Toplevel()
    win.title(L["menu_settings"])
    win.attributes("-topmost", True)
    center_window(win, 350, 650) # Сделали окно чуть выше из-за звука

    theme_map = {"light": L["theme_light"], "gray": L["theme_gray"], "black": L["theme_black"]}
    reverse_theme_map = {v: k for k, v in theme_map.items()}

    def save_all():
        selected_theme_text = combo_theme.get()
        cfg["theme"] = reverse_theme_map.get(selected_theme_text, "light")
        cfg["lang"] = combo_lang.get()
        cfg["hotkey"] = entry_hotkey.get().lower().strip()

        # --- Валидация разрешения ---
        try:
            parts = entry_res.get().lower().replace("х", "x").split("x")
            if len(parts) != 2:
                raise ValueError
            w, h = int(parts[0].strip()), int(parts[1].strip())
        except Exception:
            status_lbl.config(text=L["err_res_format"], foreground="red")
            return
        if not (320 <= w <= 7680 and 240 <= h <= 7680):
            status_lbl.config(text=L["err_res_range"], foreground="red")
            return

        # Проверка размера экрана с запасом 10%
        screen_w = win32api.GetSystemMetrics(win32con.SM_CXSCREEN)
        screen_h = win32api.GetSystemMetrics(win32con.SM_CYSCREEN)
        max_w = int(screen_w * 1.1)
        max_h = int(screen_h * 1.1)
        if w > max_w or h > max_h:
            error_msg = L["err_res_screen"].format(screen_w=screen_w, screen_h=screen_h)
            status_lbl.config(text=error_msg, foreground="red")
            return

        cfg["width"], cfg["height"] = w, h

        # --- Валидация FPS ---
        try:
            fps = int(entry_fps.get())
        except Exception:
            status_lbl.config(text=L["err_fps_format"], foreground="red")
            return
        if not (10 <= fps <= 240):
            status_lbl.config(text=L["err_fps_range"], foreground="red")
            return
        cfg["fps"] = fps

        # --- Валидация хоткея ---
        if not cfg["hotkey"]:
            status_lbl.config(text=L["status_err"], foreground="red")
            return

        cfg["sound_enabled"] = autostart_var_sound.get()
        cfg["sound_volume"] = volume_var.get()
        cfg["custom_sound"] = custom_sound_path.get()

        save_settings_file(cfg)
        gui_queue.put("restart")
        status_lbl.config(text=L["status_saved"], foreground="orange")


    def change_lang(*args):
        cfg["lang"] = combo_lang.get()
        save_settings_file(cfg)
        status_lbl.config(text=L["restart_required"], foreground="orange")
        gui_queue.put("restart")

    # Создаём status_lbl СРАЗУ, чтобы save_all и change_lang могли его использовать
    status_lbl = ttk.Label(win, text="", foreground="green")

    ttk.Label(win, text=L["lang"]).pack(pady=5)
    combo_lang = ttk.Combobox(win, values=["ru", "en", "de", "uk"], state="readonly")
    combo_lang.set(cfg["lang"])
    combo_lang.pack()
    combo_lang.bind("<<ComboboxSelected>>", change_lang)

    ttk.Label(win, text=L["theme"]).pack(pady=5)
    combo_theme = ttk.Combobox(win, values=[L["theme_light"], L["theme_gray"], L["theme_black"]], state="readonly")
    combo_theme.set(theme_map.get(cfg["theme"], L["theme_light"]))
    combo_theme.pack()

    ttk.Label(win, text=L["hotkey"]).pack(pady=5)
    hk_frame = ttk.Frame(win); hk_frame.pack()
    entry_hotkey = ttk.Entry(hk_frame, width=15)
    entry_hotkey.insert(0, cfg["hotkey"])
    entry_hotkey.pack(side=tk.LEFT)
    entry_hotkey.bind("<KeyRelease>", capture_hotkey)

    ttk.Label(win, text=L["resolution"]).pack(pady=5)
    entry_res = ttk.Entry(win, width=15)
    entry_res.insert(0, f'{cfg["width"]}x{cfg["height"]}')
    entry_res.pack()

    ttk.Label(win, text="FPS:").pack(pady=5)
    entry_fps = ttk.Entry(win, width=10)
    entry_fps.insert(0, str(cfg["fps"]))
    entry_fps.pack()

    # --- НАСТРОЙКИ ЗВУКА ---
    ttk.Label(win, text=L["sound"]).pack(pady=5)
    autostart_var_sound = tk.BooleanVar(value=cfg.get("sound_enabled", True))
    chk_sound = ttk.Checkbutton(win, text=L["sound_enable"], variable=autostart_var_sound)
    chk_sound.pack(pady=2)

    ttk.Label(win, text=L["sound_volume"]).pack(pady=2)
    volume_var = tk.DoubleVar(value=cfg.get("sound_volume", 0.5))
    scale_vol = ttk.Scale(win, from_=0.0, to=1.0, variable=volume_var, orient=tk.HORIZONTAL)
    scale_vol.pack(pady=2, fill=tk.X, padx=20)

    custom_sound_path = tk.StringVar(value=cfg.get("custom_sound", ""))
    sound_frame = ttk.Frame(win); sound_frame.pack(pady=5, fill=tk.X, padx=20)
    entry_sound = ttk.Entry(sound_frame, textvariable=custom_sound_path, state="readonly")
    entry_sound.pack(side=tk.LEFT, expand=True, fill=tk.X)
    def browse_sound():
        fp = filedialog.askopenfilename(title=L["sound_browse"], filetypes=[("Audio", "*.wav *.ogg *.mp3")])
        if fp: custom_sound_path.set(fp)
    ttk.Button(sound_frame, text="...", command=browse_sound, width=3).pack(side=tk.RIGHT, padx=5)

    ttk.Button(win, text=L["save_btn"], command=save_all).pack(pady=20)

    autostart_var = tk.BooleanVar(value=os.path.exists(os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup', "FireflyNotify.lnk")))
    chk_autostart = ttk.Checkbutton(win, text=L["autostart"], variable=autostart_var, command=lambda: toggle_autostart(autostart_var.get()))
    chk_autostart.pack(pady=5)
    status_lbl.pack()
    def on_close_settings():
        global settings_window_open
        settings_window_open = False
        win.destroy()
    win.protocol("WM_DELETE_WINDOW", on_close_settings)

    apply_theme_to_window(win, bg, fg)

def open_menu():
    global menu_open
    if menu_open: return
    menu_open = True
    cfg = load_settings()
    L = LANGUAGES.get(cfg["lang"], LANGUAGES["en"])
    bg, fg = get_theme_colors(cfg["theme"])

    root = tk.Tk()
    root.title(L["title"])
    root.attributes("-topmost", True)
    center_window(root, 300, 250)

    def on_close():
        global menu_open
        menu_open = False
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_close)

    ttk.Button(root, text=L["menu_add"], command=lambda: open_add_reminder(cfg, L)).pack(pady=10, fill=tk.X, padx=20)
    ttk.Button(root, text=L["menu_list"], command=lambda: open_reminder_manager(cfg, L)).pack(pady=5, fill=tk.X, padx=20)
    ttk.Button(root, text=L["menu_settings"], command=lambda: open_settings_window(cfg, L)).pack(pady=10, fill=tk.X, padx=20)
    apply_theme_to_window(root, bg, fg)
    root.mainloop()

def toggle_autostart(enable: bool):
    import win32com.client
    startup_dir = os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup')
    shortcut_path = os.path.join(startup_dir, "FireflyNotify.lnk")

    if enable:
        if getattr(sys, 'frozen', False):
            exe_path = sys.executable
            arguments = ""
        else:
            exe_path = sys.executable.replace("python.exe", "pythonw.exe")
            arguments = f'"{os.path.abspath(__file__)}"'
        try:
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = exe_path
            shortcut.Arguments = arguments
            shortcut.WorkingDirectory = BASE_DIR
            shortcut.save()
        except Exception as e: print(f"Ошибка: {e}")
    else:
        if os.path.exists(shortcut_path):
            try: os.remove(shortcut_path)
            except Exception as e: print(f"Ошибка: {e}")

def open_add_by_hotkey():
    """Открывает окно добавления напоминания по хоткею."""
    def _run():
        root = tk.Tk()
        root.withdraw()
        cfg = load_settings()
        L = LANGUAGES.get(cfg["lang"], LANGUAGES["en"])
        open_add_reminder(cfg, L)
        root.mainloop()
    threading.Thread(target=_run, daemon=True).start()

def restart_application():
    """Перезапуск: новый процесс, без bat/ping/cmd."""
    global menu_open, add_window_open, list_window_open, settings_window_open
    menu_open = False
    add_window_open = False
    list_window_open = False
    settings_window_open = False
    try:
        pygame.quit()
    except Exception:
        pass

    env = os.environ.copy()
    env.pop('_MEIPASS2', None)   # чтобы дочерний распаковался сам, а не лез в папку родителя
    subprocess.Popen([sys.executable], env=env)
    os._exit(0)

    import tempfile
    exe = sys.executable
    bat = os.path.join(tempfile.gettempdir(), "firefly_restart.bat")
    with open(bat, "w", encoding="utf-8") as f:
        f.write('@echo off\r\n')
        f.write('ping -n 3 127.0.0.1 >nul\r\n')   # ~2 сек, работает БЕЗ консоли (timeout — нет)
        f.write(f'start "" "{exe}"\r\n')
        f.write('del "%~f0"\r\n')                  # лаунчер удаляет сам себя

    env = os.environ.copy()
    env.pop('_MEIPASS2', None)                     # на всякий случай, без контекста родителя

    subprocess.Popen(
        ['cmd.exe', '/c', bat],
        env=env,
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NO_WINDOW,
    )
    os._exit(0)

# --- TRAY ---
def create_icon_if_missing():
    icon_path = os.path.join(BASE_DIR, "icon.ico")
    if not os.path.exists(icon_path):
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        #Main color
        d.ellipse((16, 16, 48, 48), fill=(140, 173, 255, 190))
        #Sub color
        d.ellipse((24, 24, 32, 32), fill=(255, 255, 255, 150))
        img.save(icon_path, format='ICO')

def run_tray(hwnd):
    cfg = load_settings()
    L = LANGUAGES.get(cfg["lang"], LANGUAGES["en"])

    def quit_app(icon, item):
        icon.stop()
        pygame.quit()
        os._exit(0)

    def tray_open_menu(icon, item): threading.Thread(target=open_menu, daemon=True).start()

    def tray_open_add(icon, item):
        def run():
            root = tk.Tk(); root.withdraw()
            cfg = load_settings(); L = LANGUAGES.get(cfg["lang"], LANGUAGES["en"])
            open_add_reminder(cfg, L)
            root.mainloop()
        threading.Thread(target=run, daemon=True).start()

    def tray_open_list(icon, item):
        def run():
            root = tk.Tk(); root.withdraw()
            cfg = load_settings(); L = LANGUAGES.get(cfg["lang"], LANGUAGES["en"])
            open_reminder_manager(cfg, L)
            root.mainloop()
        threading.Thread(target=run, daemon=True).start()

    def tray_open_settings(icon, item):
        def run():
            root = tk.Tk(); root.withdraw()
            cfg = load_settings(); L = LANGUAGES.get(cfg["lang"], LANGUAGES["en"])
            open_settings_window(cfg, L)
            root.mainloop()
        threading.Thread(target=run, daemon=True).start()

    menu = pystray.Menu(
        pystray.MenuItem(L["tray_open"], tray_open_menu, default=True),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(L["tray_add"], tray_open_add),
        pystray.MenuItem(L["tray_list"], tray_open_list),
        pystray.MenuItem(L["tray_settings"], tray_open_settings),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(L["tray_exit"], quit_app)
    )

    icon_path = os.path.join(BASE_DIR, "icon.ico")
    image = Image.open(icon_path)

    icon = pystray.Icon("Firefly", image, "Firefly Notifications", menu)
    icon.run()

# --- MAIN LOOP ---
def main():
    cleanup_old_mei_folders()
    create_icon_if_missing()
    cfg = load_settings()
    w, h, fps_target = cfg["width"], cfg["height"], cfg["fps"]
    hotkey_str = cfg["hotkey"]

    pygame.display.init(); pygame.font.init()
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512) # Инициализация звука

    # Загрузка звука
    sound_obj = None
    if cfg.get("custom_sound") and os.path.exists(cfg["custom_sound"]):
        try: sound_obj = pygame.mixer.Sound(cfg["custom_sound"])
        except Exception: pass
    if not sound_obj:
        sound_obj = generate_default_sound()
    sound_obj.set_volume(cfg.get("sound_volume", 0.5))

    pygame.display.set_mode((w, h), pygame.NOFRAME)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Segoe UI", 14)

    hwnd = pygame.display.get_wm_info()["window"]
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | _WS_EX_LAYERED | _WS_EX_TRANSPARENT)
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)
    # Убираем иконку из панели задач, оставляя окно живым
    ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style | 0x00000080) # WS_EX_TOOLWINDOW

    screen_dc = win32gui.GetDC(0); mem_dc = win32gui.CreateCompatibleDC(screen_dc)
    bmi = ctypes.create_string_buffer(40); ctypes.memset(bmi, 0, 40)
    ctypes.cast(bmi, ctypes.POINTER(ctypes.c_uint32))[0] = 40
    ctypes.cast(bmi, ctypes.POINTER(ctypes.c_int32))[1] = w
    ctypes.cast(bmi, ctypes.POINTER(ctypes.c_int32))[2] = -h
    ctypes.cast(bmi, ctypes.POINTER(ctypes.c_uint16))[6] = 1
    ctypes.cast(bmi, ctypes.POINTER(ctypes.c_uint16))[7] = 32
    bits_ptr = ctypes.c_void_p()
    hbm = ctypes.windll.gdi32.CreateDIBSection(screen_dc, bmi, 0, ctypes.byref(bits_ptr), None, 0)
    old_bmp = win32gui.SelectObject(mem_dc, hbm)

    fireflies, render_surf = [], pygame.Surface((w, h), pygame.SRCALPHA).convert_alpha()
    frame_counter, is_transparent = 0, True
    is_window_cleared = False
    last_check_time, reminders = 0, load_reminders()
    shown_in_this_minute, last_minute = set(), ""

    threading.Thread(target=run_tray, args=(hwnd,), daemon=True).start()

    try: keyboard.add_hotkey(hotkey_str, open_add_by_hotkey)
    except Exception: pass

    running = True
    while running:
        if len(fireflies) == 0:
            if not is_window_cleared:
                render_surf.fill((0, 0, 0, 0))
                raw_data = pygame.image.tostring(render_surf, "RGBA")
                arr = np.frombuffer(raw_data, dtype=np.uint8).reshape((h, w, 4)).copy()
                ctypes.memmove(bits_ptr, arr.tobytes(), w * h * 4)
                blend = _BLENDFUNCTION(0, 0, 255, 1)
                ctypes.windll.user32.UpdateLayeredWindow(hwnd, screen_dc, ctypes.byref(ctypes.wintypes.POINT(0, 0)), ctypes.byref(ctypes.wintypes.SIZE(w, h)), mem_dc, ctypes.byref(ctypes.wintypes.POINT(0, 0)), 0, ctypes.byref(blend), 2)
                is_window_cleared = True

            pygame.time.wait(100)
            dt = 0.1
        else:
            is_window_cleared = False
            dt = clock.tick(fps_target) / 1000.0

        current_time = pygame.time.get_ticks()
        if current_time - last_check_time >= 1000:
            last_check_time = current_time
            if not gui_queue.empty():
                action = gui_queue.get()
                if action == "reload":
                    reminders = load_reminders()
                elif action == "restart":  # <-- Добавьте эту ветку
                    restart_application()
                elif action == "settings_changed":
                    new_cfg = load_settings()
                    if new_cfg["hotkey"] != hotkey_str:
                        try: keyboard.remove_hotkey(hotkey_str)
                        except Exception: pass
                        hotkey_str = new_cfg["hotkey"]
                        try: keyboard.add_hotkey(hotkey_str, open_add_by_hotkey)
                        except Exception: pass

                    # Обновляем настройки звука на лету
                    sound_obj.set_volume(new_cfg.get("sound_volume", 0.5))
                    if new_cfg.get("custom_sound") != cfg.get("custom_sound"):
                        cfg["custom_sound"] = new_cfg["custom_sound"]
                        if cfg["custom_sound"] and os.path.exists(cfg["custom_sound"]):
                            try: sound_obj = pygame.mixer.Sound(cfg["custom_sound"])
                            except Exception: pass
                        else:
                            sound_obj = generate_default_sound()
                        sound_obj.set_volume(new_cfg.get("sound_volume", 0.5))

            now = datetime.datetime.now(); current_hm = now.strftime("%H:%M"); to_remove = []
            if last_minute != current_hm: shown_in_this_minute.clear(); last_minute = current_hm
            for rem in reminders:
                if rem.get("time") == current_hm and f"{rem.get('text')}_{rem.get('time')}" not in shown_in_this_minute:
                    msg, app_target = rem.get("text", ""), rem.get("app", "none")
                    if len(fireflies) < MAX_FIREFLIES:
                        fireflies.append(Firefly(random.randint(100, w-100), random.randint(100, h-100), msg, app_target))
                        show_windows_notification(msg, app_target)
                    shown_in_this_minute.add(f"{rem.get('text')}_{rem.get('time')}")
                    if rem.get("repeat") == "once": to_remove.append(rem)
            if to_remove:
                for rem in to_remove:
                    if rem in reminders: reminders.remove(rem)
                save_reminders(reminders)

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                win32gui.ShowWindow(hwnd, win32con.SW_HIDE)

        if len(fireflies) > 0:
            mx, my = win32api.GetCursorPos()
            mouse_over = any(ff.contains(mx, my) for ff in fireflies)
            if mouse_over and is_transparent:
                win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) & ~_WS_EX_TRANSPARENT); is_transparent = False
            elif not mouse_over and not is_transparent:
                win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | _WS_EX_TRANSPARENT); is_transparent = True

            if pygame.mouse.get_pressed()[0]:
                for i in range(len(fireflies) - 1, -1, -1):
                    ff = fireflies[i]
                    if ff.contains(mx, my):
                        open_app(ff.message, ff.app_target)
                        fireflies.pop(i)
                        break

            for ff in fireflies: ff.update(dt, w, h, sound_obj, cfg.get("sound_enabled", True))

            frame_counter += 1
            if frame_counter % 2 == 0:
                render_surf.fill((0, 0, 0, 0))
                for ff in fireflies: ff.draw(render_surf)
                for ff in fireflies: ff.draw_ui(render_surf, font)
                raw_data = pygame.image.tostring(render_surf, "RGBA")
                arr = np.frombuffer(raw_data, dtype=np.uint8).reshape((h, w, 4)).copy()
                alpha = arr[:, :, 3].astype(np.uint16)
                arr[:, :, 0] = (arr[:, :, 0].astype(np.uint16) * alpha) // 255
                arr[:, :, 1] = (arr[:, :, 1].astype(np.uint16) * alpha) // 255
                arr[:, :, 2] = (arr[:, :, 2].astype(np.uint16) * alpha) // 255
                ctypes.memmove(bits_ptr, arr[:, :, [2, 1, 0, 3]].tobytes(), w * h * 4)
                blend = _BLENDFUNCTION(0, 0, 255, 1)
                ctypes.windll.user32.UpdateLayeredWindow(hwnd, screen_dc, ctypes.byref(ctypes.wintypes.POINT(0, 0)), ctypes.byref(ctypes.wintypes.SIZE(w, h)), mem_dc, ctypes.byref(ctypes.wintypes.POINT(0, 0)), 0, ctypes.byref(blend), 2)

    keyboard.unhook_all()
    win32gui.SelectObject(mem_dc, old_bmp); win32gui.DeleteObject(hbm); win32gui.DeleteDC(mem_dc); win32gui.ReleaseDC(0, screen_dc)
    pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()
