"""
Auto Clicker Sushi - 自動クリッカーアプリケーション
Version 1.0.0
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
import configparser
import os
from pynput import mouse, keyboard
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Listener as KeyboardListener

APP_NAME = "auto clicker sushi"
APP_VERSION = "1.0.0"
CONFIG_FILE = "auto_clicker.ini"

# デフォルト設定
DEFAULT_CONFIG = {
    "trigger_key": "f8",
    "mouse_button": "left",
    "click_interval": "100",
    "press_duration": "0",
    "start_delay": "3",
    "always_on_top": "0"
}

class AutoClicker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} ver {APP_VERSION}")
        self.root.geometry("350x500")
        self.root.resizable(False, False)
        
        # 状態変数
        self.is_clicking = False
        self.is_countdown = False
        self.click_count = 0
        self.click_thread = None
        self.countdown_thread = None
        self.mouse_controller = MouseController()
        self.keyboard_listener = None
        
        # 設定読み込み
        self.config = self.load_config()
        
        # GUI構築
        self.setup_gui()
        
        # キーボードリスナー開始
        self.start_keyboard_listener()
        
        # 終了時の処理
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def load_config(self):
        """設定ファイルを読み込む"""
        config = configparser.ConfigParser()
        try:
            if os.path.exists(CONFIG_FILE):
                config.read(CONFIG_FILE, encoding='utf-8')
                if 'Settings' in config:
                    return {
                        "trigger_key": config.get('Settings', 'trigger_key', fallback=DEFAULT_CONFIG['trigger_key']),
                        "mouse_button": config.get('Settings', 'mouse_button', fallback=DEFAULT_CONFIG['mouse_button']),
                        "click_interval": config.get('Settings', 'click_interval', fallback=DEFAULT_CONFIG['click_interval']),
                        "press_duration": config.get('Settings', 'press_duration', fallback=DEFAULT_CONFIG['press_duration']),
                        "start_delay": config.get('Settings', 'start_delay', fallback=DEFAULT_CONFIG['start_delay']),
                        "always_on_top": config.get('Settings', 'always_on_top', fallback=DEFAULT_CONFIG['always_on_top'])
                    }
        except Exception as e:
            print(f"設定読み込みエラー: {e}")
        return DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """設定をファイルに保存"""
        try:
            config = configparser.ConfigParser()
            config['Settings'] = {
                'trigger_key': self.trigger_key_var.get(),
                'mouse_button': self.mouse_button_var.get(),
                'click_interval': self.interval_var.get(),
                'press_duration': self.duration_var.get(),
                'start_delay': self.start_delay_var.get(),
                'always_on_top': str(self.always_on_top_var.get())
            }
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                config.write(f)
        except Exception as e:
            print(f"設定保存エラー: {e}")
    
    def setup_gui(self):
        """GUIを構築"""
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ステータス表示
        status_frame = ttk.LabelFrame(main_frame, text="ステータス", padding="10")
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.status_var = tk.StringVar(value="停止中")
        self.status_label = tk.Label(
            status_frame, 
            textvariable=self.status_var, 
            font=("Arial", 24, "bold"),
            fg="red"
        )
        self.status_label.pack()
        
        # クリックカウント
        self.count_var = tk.StringVar(value="クリック数: 0")
        count_label = ttk.Label(status_frame, textvariable=self.count_var, font=("Arial", 12))
        count_label.pack(pady=(5, 0))
        
        # 設定フレーム
        settings_frame = ttk.LabelFrame(main_frame, text="設定", padding="10")
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # トリガーキー
        key_frame = ttk.Frame(settings_frame)
        key_frame.pack(fill=tk.X, pady=2)
        ttk.Label(key_frame, text="トリガーキー:").pack(side=tk.LEFT)
        self.trigger_key_var = tk.StringVar(value=self.config["trigger_key"])
        key_combo = ttk.Combobox(
            key_frame, 
            textvariable=self.trigger_key_var,
            values=["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12"],
            state="readonly",
            width=10
        )
        key_combo.pack(side=tk.RIGHT)
        key_combo.bind("<<ComboboxSelected>>", lambda e: self.on_setting_change())
        
        # マウスボタン
        button_frame = ttk.Frame(settings_frame)
        button_frame.pack(fill=tk.X, pady=2)
        ttk.Label(button_frame, text="クリックボタン:").pack(side=tk.LEFT)
        self.mouse_button_var = tk.StringVar(value=self.config["mouse_button"])
        button_combo = ttk.Combobox(
            button_frame, 
            textvariable=self.mouse_button_var,
            values=["left", "right"],
            state="readonly",
            width=10
        )
        button_combo.pack(side=tk.RIGHT)
        button_combo.bind("<<ComboboxSelected>>", lambda e: self.on_setting_change())
        
        # クリック間隔
        interval_frame = ttk.Frame(settings_frame)
        interval_frame.pack(fill=tk.X, pady=2)
        ttk.Label(interval_frame, text="クリック間隔 (ms):").pack(side=tk.LEFT)
        self.interval_var = tk.StringVar(value=str(self.config["click_interval"]))
        interval_entry = ttk.Entry(interval_frame, textvariable=self.interval_var, width=12)
        interval_entry.pack(side=tk.RIGHT)
        interval_entry.bind("<FocusOut>", lambda e: self.on_setting_change())
        interval_entry.bind("<Return>", lambda e: self.on_setting_change())
        
        # 押下時間
        duration_frame = ttk.Frame(settings_frame)
        duration_frame.pack(fill=tk.X, pady=2)
        ttk.Label(duration_frame, text="押下時間 (ms):").pack(side=tk.LEFT)
        self.duration_var = tk.StringVar(value=str(self.config["press_duration"]))
        duration_entry = ttk.Entry(duration_frame, textvariable=self.duration_var, width=12)
        duration_entry.pack(side=tk.RIGHT)
        duration_entry.bind("<FocusOut>", lambda e: self.on_setting_change())
        duration_entry.bind("<Return>", lambda e: self.on_setting_change())
        
        # 開始時間（カウントダウン）
        delay_frame = ttk.Frame(settings_frame)
        delay_frame.pack(fill=tk.X, pady=2)
        ttk.Label(delay_frame, text="開始時間 (秒):").pack(side=tk.LEFT)
        self.start_delay_var = tk.StringVar(value=str(self.config["start_delay"]))
        delay_entry = ttk.Entry(delay_frame, textvariable=self.start_delay_var, width=12)
        delay_entry.pack(side=tk.RIGHT)
        delay_entry.bind("<FocusOut>", lambda e: self.on_setting_change())
        delay_entry.bind("<Return>", lambda e: self.on_setting_change())
        
        # 常に手前に表示
        self.always_on_top_var = tk.IntVar(value=int(self.config["always_on_top"]))
        always_on_top_check = ttk.Checkbutton(
            settings_frame,
            text="常に手前に表示",
            variable=self.always_on_top_var,
            command=self.on_always_on_top_change
        )
        always_on_top_check.pack(fill=tk.X, pady=(5, 0))
        
        # 初期状態を適用
        self.root.attributes('-topmost', bool(self.always_on_top_var.get()))
        
        # 操作ボタン
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=10)
        
        self.toggle_button = ttk.Button(
            control_frame, 
            text="開始 (F8)", 
            command=self.toggle_clicking
        )
        self.toggle_button.pack(expand=True, fill=tk.X)
        
        # 使い方
        help_frame = ttk.LabelFrame(main_frame, text="使い方", padding="10")
        help_frame.pack(fill=tk.BOTH, expand=True)
        
        help_text = f"• トリガーキーを押すと連打開始/停止\n• クリック間隔: クリック同士の間隔\n• 押下時間: ボタンを押してから離すまでの時間\n  (0 = 即座に離す)\n• 開始時間: カウントダウン後に連打開始"
        help_label = ttk.Label(help_frame, text=help_text, justify=tk.LEFT)
        help_label.pack(anchor=tk.W)
        
        # ボタンテキスト更新
        self.update_button_text()
    
    def update_button_text(self):
        """トグルボタンのテキストを更新"""
        key = self.trigger_key_var.get().upper()
        if self.is_clicking or self.is_countdown:
            self.toggle_button.config(text=f"停止 ({key})")
        else:
            self.toggle_button.config(text=f"開始 ({key})")
    
    def on_setting_change(self):
        """設定変更時の処理"""
        self.save_config()
        self.update_button_text()
        # キーボードリスナーを再起動
        self.restart_keyboard_listener()
    
    def on_always_on_top_change(self):
        """常に手前に表示の切り替え"""
        self.root.attributes('-topmost', bool(self.always_on_top_var.get()))
        self.save_config()
    
    def start_keyboard_listener(self):
        """キーボードリスナーを開始"""
        self.keyboard_listener = KeyboardListener(on_press=self.on_key_press)
        self.keyboard_listener.start()
    
    def restart_keyboard_listener(self):
        """キーボードリスナーを再起動"""
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        self.start_keyboard_listener()
    
    def on_key_press(self, key):
        """キー押下時の処理"""
        try:
            trigger = self.trigger_key_var.get().lower()
            key_name = None
            
            if hasattr(key, 'name'):
                key_name = key.name.lower()
            
            if key_name == trigger:
                # GUIスレッドで実行
                self.root.after(0, self.toggle_clicking)
        except Exception as e:
            print(f"キー処理エラー: {e}")
    
    def toggle_clicking(self):
        """クリックの開始/停止を切り替え"""
        if self.is_clicking or self.is_countdown:
            self.stop_clicking()
        else:
            self.start_countdown()
    
    def start_countdown(self):
        """カウントダウンを開始"""
        self.is_countdown = True
        self.update_button_text()
        
        # カウントダウンスレッド開始
        self.countdown_thread = threading.Thread(target=self.countdown_loop, daemon=True)
        self.countdown_thread.start()
    
    def countdown_loop(self):
        """カウントダウンループ"""
        try:
            delay = int(self.start_delay_var.get())
            for i in range(delay, 0, -1):
                if not self.is_countdown:
                    return
                self.root.after(0, lambda sec=i: self.update_countdown_display(sec))
                time.sleep(1)
            
            if self.is_countdown:
                self.root.after(0, self.start_clicking)
        except Exception as e:
            print(f"カウントダウンエラー: {e}")
            self.root.after(0, self.stop_clicking)
    
    def update_countdown_display(self, seconds):
        """カウントダウン表示を更新"""
        self.status_var.set(f"{seconds}")
        self.status_label.config(fg="orange")
    
    def start_clicking(self):
        """連打を開始"""
        self.is_countdown = False
        self.is_clicking = True
        self.click_count = 0
        self.update_count_display()
        self.status_var.set("連打中")
        self.status_label.config(fg="green")
        self.update_button_text()
        
        # クリックスレッド開始
        self.click_thread = threading.Thread(target=self.click_loop, daemon=True)
        self.click_thread.start()
    
    def stop_clicking(self):
        """連打を停止"""
        self.is_clicking = False
        self.is_countdown = False
        self.status_var.set("停止中")
        self.status_label.config(fg="red")
        self.update_button_text()
    
    def click_loop(self):
        """クリックループ"""
        while self.is_clicking:
            try:
                # マウスボタン取得
                button = Button.left if self.mouse_button_var.get() == "left" else Button.right
                
                # 押下時間取得
                duration = int(self.duration_var.get())
                
                if duration > 0:
                    # 押下時間がある場合
                    self.mouse_controller.press(button)
                    time.sleep(duration / 1000.0)
                    self.mouse_controller.release(button)
                else:
                    # 即座にクリック
                    self.mouse_controller.click(button)
                
                # カウント更新
                self.click_count += 1
                self.root.after(0, self.update_count_display)
                
                # 間隔待機
                interval = int(self.interval_var.get())
                time.sleep(interval / 1000.0)
                
            except Exception as e:
                print(f"クリックエラー: {e}")
                break
    
    def update_count_display(self):
        """クリックカウント表示を更新"""
        self.count_var.set(f"クリック数: {self.click_count}")
    
    def on_closing(self):
        """終了時の処理"""
        self.is_clicking = False
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        self.save_config()
        self.root.destroy()
    
    def run(self):
        """アプリケーションを実行"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AutoClicker()
    app.run()
