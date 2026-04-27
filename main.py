import os
import sys
import subprocess

def check_and_install_libs():
    libs = {"cv2": "opencv-python", "numpy": "numpy", "PIL": "Pillow", "requests": "requests"}
    for lib_import, pip_name in libs.items():
        try:
            __import__(lib_import)
        except ImportError:
            print(f"[*] Dang cai dat thu vien con thieu: {pip_name}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])

check_and_install_libs()

import json
import time
import threading
import urllib.request
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import cv2
import numpy as np
import queue
import lzma
from PIL import Image, ImageTk

class AntidetectApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bypass & Auto Login Liên Quân (By Trường Phan)")
        self.root.geometry("1150x850")
        
        self.bg_color = "#1E2024"
        self.panel_color = "#2B2F36"
        self.accent_color = "#3498DB"
        self.text_color = "#FFFFFF"
        self.root.configure(bg=self.bg_color)

        self.config_file = "config.json"
        saved_path = self.load_config_path()
        self.ld_path = tk.StringVar(value=saved_path)
        self.ld_path.trace_add("write", self.save_config_path)

        # Link tải Frida Server bản chuẩn cho LDPlayer 9 (x86_64)
        self.hook_url = "https://github.com/frida/frida/releases/download/17.9.1/frida-server-17.9.1-android-x86_64.xz"
        self.active_bypass_tasks = 0

        self.is_bot_running = False
        self.start_time = 0
        self.accounts = []
        self.file_name = "accounts.txt"
        
        self.script_file = "script.json"
        self.script_steps = self.load_script()

        self.setup_styles()
        self.build_ui()
        self.load_vms()
        self.load_accounts()
        self.refresh_script_tree()

        self.update_timer()

    def load_config_path(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("ld_path", r"C:\LDPlayer\LDPlayer9")
            except: pass
        return r"C:\LDPlayer\LDPlayer9"

    def save_config_path(self, *args):
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump({"ld_path": self.ld_path.get()}, f, indent=4)
        except: pass
            
    def load_script(self):
        if os.path.exists(self.script_file):
            try:
                with open(self.script_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except: pass
        return [
            {"action": "Xóa Data App", "value": "com.garena.gaslite", "timeout": 5, "delay": 2, "retries": 1},
            {"action": "Mở App", "value": "com.garena.gaslite", "timeout": 5, "delay": 2, "retries": 1}
        ]

    def save_script(self):
        try:
            with open(self.script_file, "w", encoding="utf-8") as f:
                json.dump(self.script_steps, f, indent=4, ensure_ascii=False)
        except Exception as e:
            self.log(f"Lỗi lưu kịch bản: {e}")

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background=self.bg_color)
        style.configure('Panel.TFrame', background=self.panel_color)
        style.configure('TLabel', background=self.bg_color, foreground=self.text_color, font=('Segoe UI', 10, 'bold'))
        style.configure('Panel.TLabel', background=self.panel_color, foreground=self.text_color, font=('Segoe UI', 10, 'bold'))
        style.configure('TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('TNotebook.Tab', background=self.panel_color, foreground="#999999", padding=[15, 10], font=('Segoe UI', 11, 'bold'), borderwidth=0)
        style.map('TNotebook.Tab', background=[('selected', self.bg_color)], foreground=[('selected', self.accent_color)])
        style.configure('Treeview', background=self.panel_color, fieldbackground=self.panel_color, foreground=self.text_color, rowheight=30, font=('Segoe UI', 11))
        style.configure('Treeview.Heading', background="#1E2024", foreground=self.accent_color, font=('Segoe UI', 11, 'bold'))

    def build_ui(self):
        footer = tk.Frame(self.root, bg="#111214", height=45)
        footer.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Label(footer, text="🔥 Phát triển bởi Phan Quan Trường 2026", bg="#111214", fg="#2ECC71", font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=20, pady=10)
        tk.Label(footer, text="⏱ Thời gian: 0s", bg="#111214", fg="#FFFFFF", font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=20, pady=10)
        self.lbl_timer = footer.winfo_children()[1]
        tk.Label(footer, text="💖 Bank: KienLongBank - TK: 24243939", bg="#111214", fg="#F1C40F", font=('Segoe UI', 12, 'bold')).pack(side=tk.RIGHT, padx=20, pady=10)

        header = ttk.Frame(self.root, padding=15); header.pack(fill=tk.X)
        ttk.Label(header, text="LDPlayer Path:").grid(row=0, column=0, sticky=tk.W, pady=5)
        tk.Entry(header, textvariable=self.ld_path, width=40, bg=self.panel_color, fg=self.text_color, font=('Segoe UI', 10), borderwidth=0).grid(row=0, column=1, padx=10, pady=5, ipady=4)
        
        vm_frame = tk.Frame(header, bg=self.panel_color)
        vm_frame.grid(row=1, column=1, rowspan=2, padx=10, pady=5, sticky=tk.NW)
        vm_scroll = ttk.Scrollbar(vm_frame, orient=tk.VERTICAL)
        vm_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.vm_tree = ttk.Treeview(vm_frame, columns=("check", "name"), show="headings", height=4, yscrollcommand=vm_scroll.set)
        vm_scroll.config(command=self.vm_tree.yview)
        self.vm_tree.heading("check", text="✔"); self.vm_tree.heading("name", text="Danh sách LDPlayer")
        self.vm_tree.column("check", width=45, anchor=tk.CENTER); self.vm_tree.column("name", width=250)
        self.vm_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.vm_tree.bind('<ButtonRelease-1>', self.on_vm_tree_click)
        self.vm_tree.tag_configure('checked', foreground='#F1C40F', font=('Segoe UI', 12, 'bold'))
        
        btn_frame = tk.Frame(header, bg=self.bg_color)
        btn_frame.grid(row=1, column=2, sticky=tk.N, pady=5)
        tk.Button(btn_frame, text="Làm mới máy ảo", command=self.load_vms, bg="#3A3F47", fg="white", width=15, font=('Segoe UI', 9, 'bold'), relief=tk.FLAT).pack(pady=2)
        tk.Button(btn_frame, text="☑ Chọn Hết LD", command=lambda: self.toggle_all_vms("☑"), bg="#2980B9", fg="white", width=15, font=('Segoe UI', 9, 'bold'), relief=tk.FLAT).pack(pady=2)

        self.nb = ttk.Notebook(self.root); self.nb.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        tabs = [
            (" 1: Bypass (Sys_Update) ", self.tab_bypass), 
            (" 2: Kết Quả (LOG) ", self.tab_result), 
            (" 3: Auto Đăng Nhập ", self.tab_autologin),
            (" 4: Cấu Hình Kịch Bản (Macro) ", self.tab_macro)
        ]
        for text, func in tabs:
            frame = ttk.Frame(self.nb, style='Panel.TFrame')
            self.nb.add(frame, text=text); func(frame)

    def on_vm_tree_click(self, event):
        region = self.vm_tree.identify("region", event.x, event.y)
        if region == "cell" and self.vm_tree.identify_column(event.x) == '#1':
            item_id = self.vm_tree.identify_row(event.y)
            vals = list(self.vm_tree.item(item_id, 'values'))
            vals[0] = "☐" if vals[0] == "☑" else "☑"
            tags = ('checked',) if vals[0] == "☑" else ()
            self.vm_tree.item(item_id, values=vals, tags=tags)

    def toggle_all_vms(self, state):
        for item_id in self.vm_tree.get_children():
            vals = list(self.vm_tree.item(item_id, 'values'))
            vals[0] = state
            tags = ('checked',) if state == "☑" else ()
            self.vm_tree.item(item_id, values=vals, tags=tags)

    def get_selected_vms(self):
        return [self.vm_tree.item(item_id, 'values')[1].split('-')[0].strip() for item_id in self.vm_tree.get_children() if self.vm_tree.item(item_id, 'values')[0] == "☑"]

    def load_vms(self):
        for item in self.vm_tree.get_children(): self.vm_tree.delete(item)
        for l in self.ldc("list2").split('\n'):
            p = l.split(',')
            if len(p) >= 2: self.vm_tree.insert("", tk.END, values=("☐", f"{p[0]} - {p[1]}"))

    def tab_bypass(self, p):
        ttk.Label(p, text="CHỈ CHẠY SYS_UPDATE BẢO VỆ NỀN", style='Panel.TLabel', font=('Segoe UI', 18, 'bold'), foreground="#E74C3C").pack(pady=(60, 20))
        ttk.Label(p, text="(Tự động tải file 'hook' & Lưu đường dẫn LDPlayer. Bật Root LD trước để chạy cực nhanh)", style='Panel.TLabel', foreground="#F1C40F").pack()
        self.btn_bypass = tk.Button(p, text="🛡️ BẬT BẢO VỆ SYS_UPDATE", command=self.start_bypass_process, bg="#C0392B", fg="white", font=('Segoe UI', 16, 'bold'), relief=tk.FLAT, padx=60, pady=20)
        self.btn_bypass.pack(pady=40)

    def tab_result(self, p):
        top_f = tk.Frame(p, bg=self.panel_color); top_f.pack(fill=tk.X, pady=10)
        self.lbl_status = ttk.Label(top_f, text="TRẠNG THÁI: ĐANG CHỜ LỆNH...", style='Panel.TLabel', font=('Segoe UI', 16, 'bold'), foreground="#F1C40F")
        self.lbl_status.pack(side=tk.LEFT, padx=20)
        tk.Button(top_f, text="🗑 XÓA LOG", command=self.clear_log, bg="#E74C3C", fg="white", font=('Segoe UI', 10, 'bold'), relief=tk.FLAT, padx=10, pady=2).pack(side=tk.RIGHT, padx=20)
        self.txt_log = tk.Text(p, bg="black", fg="#00FF00", font=("Consolas", 11), state=tk.DISABLED, borderwidth=0)
        self.txt_log.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

    def clear_log(self):
        self.txt_log.config(state=tk.NORMAL); self.txt_log.delete(1.0, tk.END); self.txt_log.config(state=tk.DISABLED)

    def tab_autologin(self, p):
        left_p = tk.Frame(p, bg=self.panel_color); left_p.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=15, pady=15)
        toolbar = tk.Frame(left_p, bg=self.panel_color); toolbar.pack(fill=tk.X, pady=(0, 5))
        
        tk.Button(toolbar, text="📁 Nhập File", font=("Segoe UI", 10, "bold"), bg="#607D8B", fg="white", command=self.import_txt).pack(side=tk.LEFT, padx=(0,5))
        tk.Button(toolbar, text="☑ Chọn Hết Acc", font=("Segoe UI", 10, "bold"), bg="#2980B9", fg="white", command=lambda: self.toggle_all_accs("☑")).pack(side=tk.LEFT, padx=(5,0))
        tk.Button(toolbar, text="☐ Bỏ Chọn Hết", font=("Segoe UI", 10, "bold"), bg="#E74C3C", fg="white", command=lambda: self.toggle_all_accs("☐")).pack(side=tk.LEFT, padx=(5,0))
        
        tree_frame = tk.Frame(left_p, bg=self.panel_color); tree_frame.pack(fill=tk.BOTH, expand=True, pady=(5,0))
        tree_scroll = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL); tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(tree_frame, columns=("check", "stt", "tk", "mk"), show="headings", height=10, yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.tree.yview)
        
        self.tree.heading("check", text="✔"); self.tree.heading("stt", text="STT"); self.tree.heading("tk", text="TK"); self.tree.heading("mk", text="MK")
        self.tree.column("check", width=45, anchor=tk.CENTER); self.tree.column("stt", width=50, anchor=tk.CENTER); self.tree.column("tk", width=150); self.tree.column("mk", width=150)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.tree.bind('<ButtonRelease-1>', self.on_acc_tree_click)
        self.tree.tag_configure('checked', foreground='#F1C40F')
        self.tree.tag_configure('success', background='#27AE60', foreground='white') 
        self.tree.tag_configure('failed', background='#C0392B', foreground='white')  
        
        right_p = tk.Frame(p, bg=self.panel_color); right_p.pack(side=tk.RIGHT, fill=tk.Y, padx=15, pady=15)
        self.btn_start = tk.Button(right_p, text="▶ CHẠY AUTO KỊCH BẢN", font=("Segoe UI", 12, "bold"), bg="#2980B9", fg="white", pady=15, width=26, command=self.start_auto)
        self.btn_start.pack(pady=(20, 20))
        self.btn_stop = tk.Button(right_p, text="⏹ DỪNG TẤT CẢ", font=("Segoe UI", 12, "bold"), bg="#7F8C8D", fg="white", pady=15, width=26, command=self.stop_auto, state=tk.DISABLED)
        self.btn_stop.pack()
        
        self.btn_mark = tk.Button(right_p, text="🟢 ĐÁNH DẤU XONG", font=("Segoe UI", 11, "bold"), bg="#27AE60", fg="white", pady=8, width=28, command=self.mark_account)
        self.btn_mark.pack(pady=(30, 5))
        self.btn_unmark = tk.Button(right_p, text="⚪ BỎ ĐÁNH DẤU", font=("Segoe UI", 11, "bold"), bg="#95A5A6", fg="white", pady=8, width=28, command=self.unmark_account)
        self.btn_unmark.pack(pady=(5, 0))

    def tab_macro(self, p):
        left_p = tk.Frame(p, bg=self.panel_color); left_p.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        lbl_info = tk.Label(left_p, text="DANH SÁCH CÁC BƯỚC", font=("Segoe UI", 11, "bold"), bg=self.panel_color, fg="#F1C40F")
        lbl_info.pack(pady=(0,5), anchor=tk.W)
        
        tree_frame = tk.Frame(left_p, bg=self.panel_color); tree_frame.pack(fill=tk.BOTH, expand=True)
        tree_scroll = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL); tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.macro_tree = ttk.Treeview(tree_frame, columns=("stt", "action", "value", "timeout", "delay", "retries"), show="headings", height=15, yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.macro_tree.yview)
        
        self.macro_tree.heading("stt", text="B"); self.macro_tree.heading("action", text="Hành Động"); self.macro_tree.heading("value", text="Giá Trị / Ảnh"); 
        self.macro_tree.heading("timeout", text="Chờ Max(s)"); self.macro_tree.heading("delay", text="Nghỉ(s)"); self.macro_tree.heading("retries", text="Lặp")
        
        self.macro_tree.column("stt", width=30, anchor=tk.CENTER); self.macro_tree.column("action", width=180); self.macro_tree.column("value", width=150);
        self.macro_tree.column("timeout", width=80, anchor=tk.CENTER); self.macro_tree.column("delay", width=60, anchor=tk.CENTER); self.macro_tree.column("retries", width=50, anchor=tk.CENTER)
        self.macro_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.macro_tree.bind('<<TreeviewSelect>>', self.on_macro_select)

        right_p = tk.Frame(p, bg=self.panel_color); right_p.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(right_p, text="TÙY CHỈNH BƯỚC", font=("Segoe UI", 12, "bold"), bg=self.panel_color, fg="#2ECC71").grid(row=0, column=0, columnspan=2, pady=(0, 15))
        tk.Label(right_p, text="Hành Động:", bg=self.panel_color, fg="white", font=("Segoe UI", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        action_list = [
            "Click Ảnh", "Check Ảnh", "Nếu KHÔNG thấy Ảnh -> Kết thúc", 
            "Nhập Tài Khoản", "Nhập Mật Khẩu", "Mở App", "Xóa Data App", 
            "Delay (Nghỉ)", "Quay lại Bước (Lặp)", "Kết thúc Kịch Bản"
        ]
        self.cb_action = ttk.Combobox(right_p, values=action_list, width=28, state="readonly", font=("Segoe UI", 10))
        self.cb_action.grid(row=1, column=1, pady=5)
        self.cb_action.set("Click Ảnh")
        
        tk.Label(right_p, text="Giá Trị (Ảnh/App/Số Bước):", bg=self.panel_color, fg="white", font=("Segoe UI", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        
        val_frame = tk.Frame(right_p, bg=self.panel_color)
        val_frame.grid(row=2, column=1, sticky=tk.W)
        self.txt_value = tk.Entry(val_frame, width=17, font=("Segoe UI", 10))
        self.txt_value.pack(side=tk.LEFT)
        tk.Button(val_frame, text="📁", command=self.browse_png, bg="#7F8C8D", fg="white", borderwidth=0, padx=5).pack(side=tk.LEFT, padx=2)
        tk.Button(val_frame, text="📸 Chụp Cắt", command=self.capture_and_crop, bg="#8E44AD", fg="white", borderwidth=0, padx=5).pack(side=tk.LEFT, padx=2)

        tk.Label(right_p, text="Time chờ Max (s):", bg=self.panel_color, fg="white", font=("Segoe UI", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.txt_timeout = tk.Entry(right_p, width=30, font=("Segoe UI", 10)); self.txt_timeout.insert(0, "10")
        self.txt_timeout.grid(row=3, column=1, pady=5)

        tk.Label(right_p, text="Nghỉ sau khi xong (s):", bg=self.panel_color, fg="white", font=("Segoe UI", 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.txt_delay = tk.Entry(right_p, width=30, font=("Segoe UI", 10)); self.txt_delay.insert(0, "1")
        self.txt_delay.grid(row=4, column=1, pady=5)

        tk.Label(right_p, text="Số lần thử (Retry):", bg=self.panel_color, fg="white", font=("Segoe UI", 10)).grid(row=5, column=0, sticky=tk.W, pady=5)
        self.txt_retries = tk.Entry(right_p, width=30, font=("Segoe UI", 10)); self.txt_retries.insert(0, "1")
        self.txt_retries.grid(row=5, column=1, pady=5)
        
        btn_f = tk.Frame(right_p, bg=self.panel_color); btn_f.grid(row=6, column=0, columnspan=2, pady=20)
        tk.Button(btn_f, text="➕ Thêm Bước", command=self.add_macro_step, bg="#27AE60", fg="white", font=("Segoe UI", 10, "bold"), width=15, pady=5).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(btn_f, text="🔄 Cập Nhật", command=self.update_macro_step, bg="#2980B9", fg="white", font=("Segoe UI", 10, "bold"), width=15, pady=5).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_f, text="❌ Xóa Bước", command=self.delete_macro_step, bg="#C0392B", fg="white", font=("Segoe UI", 10, "bold"), width=15, pady=5).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(btn_f, text="💾 LƯU", command=self.save_script_btn, bg="#8E44AD", fg="white", font=("Segoe UI", 10, "bold"), width=15, pady=5).grid(row=1, column=1, padx=5, pady=5)
        
        move_f = tk.Frame(right_p, bg=self.panel_color); move_f.grid(row=7, column=0, columnspan=2)
        tk.Button(move_f, text="▲ Đẩy Lên", command=self.move_step_up, bg="#7F8C8D", fg="white", font=("Segoe UI", 9, "bold"), width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(move_f, text="▼ Đẩy Xuống", command=self.move_step_down, bg="#7F8C8D", fg="white", font=("Segoe UI", 9, "bold"), width=12).pack(side=tk.LEFT, padx=5)

    def browse_png(self):
        file_path = filedialog.askopenfilename(initialdir=os.path.join(os.getcwd(), "png"), title="Chọn ảnh", filetypes=[("PNG Files", "*.png")])
        if file_path:
            self.txt_value.delete(0, tk.END)
            self.txt_value.insert(0, os.path.basename(file_path))

    def refresh_script_tree(self):
        for item in self.macro_tree.get_children(): self.macro_tree.delete(item)
        for i, step in enumerate(self.script_steps):
            self.macro_tree.insert("", tk.END, values=(i+1, step["action"], step.get("value", ""), step.get("timeout", 5), step.get("delay", 1), step.get("retries", 1)))

    def get_macro_inputs(self):
        return {
            "action": self.cb_action.get(),
            "value": self.txt_value.get().strip(),
            "timeout": float(self.txt_timeout.get() or 5),
            "delay": float(self.txt_delay.get() or 1),
            "retries": int(self.txt_retries.get() or 1)
        }

    def add_macro_step(self):
        self.script_steps.append(self.get_macro_inputs())
        self.refresh_script_tree(); self.save_script()

    def update_macro_step(self):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            self.script_steps[idx] = self.get_macro_inputs()
            self.refresh_script_tree(); self.save_script()

    def delete_macro_step(self):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            del self.script_steps[idx]
            self.refresh_script_tree(); self.save_script()

    def move_step_up(self):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            if idx > 0:
                self.script_steps[idx], self.script_steps[idx-1] = self.script_steps[idx-1], self.script_steps[idx]
                self.refresh_script_tree()
                self.macro_tree.selection_set(self.macro_tree.get_children()[idx-1])
                self.save_script()

    def move_step_down(self):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            if idx < len(self.script_steps) - 1:
                self.script_steps[idx], self.script_steps[idx+1] = self.script_steps[idx+1], self.script_steps[idx]
                self.refresh_script_tree()
                self.macro_tree.selection_set(self.macro_tree.get_children()[idx+1])
                self.save_script()

    def on_macro_select(self, event):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            step = self.script_steps[idx]
            self.cb_action.set(step["action"])
            self.txt_value.delete(0, tk.END); self.txt_value.insert(0, step.get("value", ""))
            self.txt_timeout.delete(0, tk.END); self.txt_timeout.insert(0, str(step.get("timeout", 5)))
            self.txt_delay.delete(0, tk.END); self.txt_delay.insert(0, str(step.get("delay", 1)))
            self.txt_retries.delete(0, tk.END); self.txt_retries.insert(0, str(step.get("retries", 1)))

    def save_script_btn(self):
        self.save_script()
        messagebox.showinfo("Thành công", "Đã lưu kịch bản Macro!")

    def capture_and_crop(self):
        vms = self.get_selected_vms()
        if not vms: return messagebox.showerror("Lỗi", "Vui lòng tick chọn (☑) đúng 1 LDPlayer ở tab 1 để chụp!")
        idx = vms[0]
        self.log(f"[LD-{idx}] Đang kéo ảnh màn hình về...")
        path_in_guest = f"/sdcard/screen_{idx}.png"
        path_in_host = f"screen_temp_{idx}.png"
        self.ldc(f'adb --index {idx} --command "shell screencap -p {path_in_guest}"', timeout=10)
        self.ldc(f'adb --index {idx} --command "pull {path_in_guest} {path_in_host}"', timeout=10)
        
        if not os.path.exists(path_in_host): return messagebox.showerror("Lỗi", "Lỗi lấy ảnh! LDPlayer đã bật chưa?")
            
        top = tk.Toplevel(self.root)
        top.title(f"Cắt Ảnh - LD-{idx}")
        img = Image.open(path_in_host)
        tk_img = ImageTk.PhotoImage(img)
        lbl_info = tk.Label(top, text="Nhấn giữ và kéo để chọn vùng. Thả ra để Lưu.", font=("Segoe UI", 11, "bold"), fg="#E74C3C")
        lbl_info.pack(pady=5)
        canvas = tk.Canvas(top, width=img.width, height=img.height, cursor="cross")
        canvas.pack(); canvas.image = tk_img; canvas.create_image(0, 0, anchor=tk.NW, image=tk_img)
        
        rect = None; start_x = start_y = 0
        def on_button_press(event):
            nonlocal rect, start_x, start_y
            start_x, start_y = event.x, event.y
            if rect: canvas.delete(rect)
            rect = canvas.create_rectangle(start_x, start_y, start_x, start_y, outline='red', width=2)
        def on_move_press(event):
            nonlocal rect
            canvas.coords(rect, start_x, start_y, event.x, event.y)
        def on_button_release(event):
            if abs(event.x - start_x) < 5 or abs(event.y - start_y) < 5: return 
            left, right = min(start_x, event.x), max(start_x, event.x)
            top_y, bottom = min(start_y, event.y), max(start_y, event.y)
            save_path = filedialog.asksaveasfilename(parent=top, initialdir=os.path.join(os.getcwd(), "png"), filetypes=[("PNG Files", "*.png")], initialfile="new_img.png")
            if save_path:
                if not save_path.endswith(".png"): save_path += ".png"
                img.crop((left, top_y, right, bottom)).save(save_path)
                messagebox.showinfo("Xong", f"Đã lưu: {os.path.basename(save_path)}", parent=top)
                
                self.txt_value.delete(0, tk.END)
                self.txt_value.insert(0, os.path.basename(save_path))
                self.log(f"📸 Cắt ảnh xong. Tên file đã tự điền vào kịch bản.")
                top.destroy()
                
        canvas.bind("<ButtonPress-1>", on_button_press); canvas.bind("<B1-Motion>", on_move_press); canvas.bind("<ButtonRelease-1>", on_button_release)
        def on_close():
            top.destroy()
            try: img.close(); os.remove(path_in_host)
            except: pass
        top.protocol("WM_DELETE_WINDOW", on_close)

    def on_acc_tree_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region == "cell" and self.tree.identify_column(event.x) == '#1':
            item_id = self.tree.identify_row(event.y)
            if not item_id: return
            vals = list(self.tree.item(item_id, 'values'))
            vals[0] = "☐" if vals[0] == "☑" else "☑"
            current_tags = list(self.tree.item(item_id, 'tags'))
            if 'checked' in current_tags: current_tags.remove('checked')
            if vals[0] == "☑": current_tags.append('checked')
            self.tree.item(item_id, values=vals, tags=tuple(current_tags))

    def toggle_all_accs(self, state):
        for item_id in self.tree.get_children():
            vals = list(self.tree.item(item_id, 'values'))
            vals[0] = state
            current_tags = list(self.tree.item(item_id, 'tags'))
            if 'checked' in current_tags: current_tags.remove('checked')
            if state == "☑": current_tags.append('checked')
            self.tree.item(item_id, values=vals, tags=tuple(current_tags))

    def get_selected_accounts(self):
        accs = []
        for item_id in self.tree.get_children():
            vals = self.tree.item(item_id, 'values')
            if vals[0] == "☑": accs.append({"id": item_id, "tk": vals[2], "mk": vals[3]})
        return accs

    def save_accounts_file(self):
        try:
            with open(self.file_name, 'w', encoding='utf-8') as f:
                for acc in self.accounts:
                    f.write(f"{acc[0]} {acc[1]} {acc[2] if len(acc)>2 else ''}\n".strip() + "\n")
        except: pass

    def mark_account(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Lỗi", "Chưa chọn tài khoản!")
        for item_id in sel:
            tags = [t for t in self.tree.item(item_id, 'tags') if t != 'failed']
            if 'success' not in tags: tags.append('success')
            self.tree.item(item_id, tags=tuple(tags))
            idx = self.tree.index(item_id)
            if idx < len(self.accounts):
                while len(self.accounts[idx]) < 3: self.accounts[idx].append("")
                self.accounts[idx][2] = 'success'
        self.save_accounts_file()

    def unmark_account(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Lỗi", "Chưa chọn tài khoản!")
        for item_id in sel:
            tags = [t for t in self.tree.item(item_id, 'tags') if t not in ['success', 'failed']]
            self.tree.item(item_id, tags=tuple(tags))
            idx = self.tree.index(item_id)
            if idx < len(self.accounts):
                while len(self.accounts[idx]) < 3: self.accounts[idx].append("")
                self.accounts[idx][2] = ''
        self.save_accounts_file()

    def import_txt(self):
        file_path = filedialog.askopenfilename(title="Chọn file TXT")
        if file_path:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) >= 2 and not any(a[0] == parts[0] for a in self.accounts):
                        self.accounts.append([parts[0], parts[1], parts[2] if len(parts) > 2 else ""])
                        item = self.tree.insert("", tk.END, values=("☐", len(self.accounts), parts[0], parts[1]))
                        if len(parts) > 2: self.tree.item(item, tags=(parts[2],))
            self.save_accounts_file()

    def load_accounts(self):
        if os.path.exists(self.file_name):
            with open(self.file_name, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        self.accounts.append([parts[0], parts[1], parts[2] if len(parts) > 2 else ""])
                        item = self.tree.insert("", tk.END, values=("☐", len(self.accounts), parts[0], parts[1]))
                        if len(parts) > 2: self.tree.item(item, tags=(parts[2],))

    def log(self, msg):
        self.root.after(0, lambda: (self.txt_log.config(state=tk.NORMAL), self.txt_log.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {msg}\n"), self.txt_log.see(tk.END), self.txt_log.config(state=tk.DISABLED)))

    def update_timer(self):
        if self.is_bot_running and self.start_time > 0:
            self.root.after(0, lambda: self.lbl_timer.config(text=f"⏱ Thời gian: {int(time.time() - self.start_time)}s"))
        self.root.after(1000, self.update_timer)

    def update_status(self, text, color):
        self.root.after(0, lambda: self.lbl_status.config(text=f"TRẠNG THÁI: {text}", foreground=color))

    def ldc(self, cmd_string, timeout=15):
        exe = os.path.join(self.ld_path.get(), "ldconsole.exe")
        try: 
            proc = subprocess.Popen(f'"{exe}" {cmd_string}', shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=0x08000000)
            out, _ = proc.communicate(timeout=timeout)
            return out.decode('utf-8', errors='ignore').strip()
        except subprocess.TimeoutExpired:
            proc.kill(); return "TIMEOUT"
        except: return "ERROR"

    def get_screen(self, idx):
        p_guest, p_host = f"/sdcard/screen_{idx}.png", f"screen_{idx}.png"
        self.ldc(f'adb --index {idx} --command "shell screencap -p {p_guest}"', 10)
        self.ldc(f'adb --index {idx} --command "pull {p_guest} {p_host}"', 10)
        img = None
        if os.path.exists(p_host):
            img = cv2.imread(p_host)
            try: os.remove(p_host)
            except: pass
        return img

    def find_image(self, idx, template_name, threshold=0.8):
        t_path = os.path.join("png", template_name)
        if not os.path.exists(t_path): return None
        screen = self.get_screen(idx)
        if screen is None: return None
        template = cv2.imread(t_path)
        if template is None: return None
        try:
            res = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(res)
            if max_val >= threshold:
                h, w = template.shape[:2]
                return (max_loc[0] + w // 2, max_loc[1] + h // 2)
        except: pass
        return None

    def click_image(self, idx, t_name, timeout=10, delay=1):
        start = time.time()
        while time.time() - start < timeout and self.is_bot_running:
            pos = self.find_image(idx, t_name)
            if pos:
                self.ldc(f'adb --index {idx} --command "shell input tap {pos[0]} {pos[1]}"')
                return True
            time.sleep(delay)
        return False

    def wait_image(self, idx, t_name, timeout=10, delay=1):
        start = time.time()
        while time.time() - start < timeout and self.is_bot_running:
            if self.find_image(idx, t_name): return True
            time.sleep(delay)
        return False

    def wait_for_boot(self, idx, max_retries=60):
        self.log(f"[LD-{idx}] Đang chờ giả lập Boot...")
        for _ in range(max_retries):
            if self.ldc(f'adb --index {idx} --command "shell getprop sys.boot_completed"').strip() == "1":
                time.sleep(1); return True
            time.sleep(0.5) 
        return False

    def check_and_start_ld(self, idx):
        if "running" not in self.ldc(f"isrunning --index {idx}"):
            self.ldc(f"launch --index {idx}"); return self.wait_for_boot(idx)
        return True

    def start_auto(self):
        vms = self.get_selected_vms(); accs = self.get_selected_accounts()
        if not vms: return messagebox.showerror("Lỗi", "Chọn LDPlayer!")
        if not accs: return messagebox.showerror("Lỗi", "Chọn tài khoản!")
        if not self.script_steps: return messagebox.showerror("Lỗi", "Kịch bản trống!")
            
        self.nb.select(1); self.is_bot_running = True; self.start_time = time.time()
        self.btn_start.config(state=tk.DISABLED); self.btn_stop.config(state=tk.NORMAL)
        self.update_status(f"ĐANG AUTO ({len(accs)} acc / {len(vms)} luồng)...", "#3498DB")
        threading.Thread(target=self.auto_login_thread, args=(vms, accs), daemon=True).start()

    def stop_auto(self):
        self.is_bot_running = False
        self.btn_start.config(state=tk.NORMAL); self.btn_stop.config(state=tk.DISABLED)
        self.update_status("ĐÃ DỪNG AUTO", "#E74C3C"); self.log("🛑 Dừng Auto.")

    def auto_login_thread(self, vms, accs):
        q = queue.Queue()
        for a in accs: q.put(a)
        threads = []
        for idx in vms:
            t = threading.Thread(target=self.vm_worker_dynamic, args=(idx, q), daemon=True)
            t.start(); threads.append(t)
        for t in threads: t.join()
        if self.is_bot_running:
            self.root.after(0, self.stop_auto); self.log("✅ Xong toàn bộ tài khoản!")

    def vm_worker_dynamic(self, idx, acc_queue):
        if not self.check_and_start_ld(idx): return
            
        while self.is_bot_running and not acc_queue.empty():
            try: acc = acc_queue.get_nowait()
            except: break
            self.log(f"[LD-{idx}] ⏳ Xử lý: {acc['tk']}")
            
            step_idx = 0
            while step_idx < len(self.script_steps) and self.is_bot_running:
                step = self.script_steps[step_idx]
                action, val, timeout, delay, retries = step.get("action"), step.get("value", ""), float(step.get("timeout", 5)), float(step.get("delay", 1)), int(step.get("retries", 1))
                
                if action == "Kết thúc Kịch Bản":
                    self.log(f"[LD-{idx}] 🛑 Gặp lệnh KẾT THÚC kịch bản."); break
                    
                if action == "Quay lại Bước (Lặp)":
                    try:
                        target = int(val) - 1
                        if 0 <= target < len(self.script_steps):
                            self.log(f"[LD-{idx}] 🔄 Quay lại Bước {val}"); step_idx = target; time.sleep(delay); continue
                    except: pass
                    step_idx += 1; continue

                success = False
                for r in range(retries):
                    if not self.is_bot_running: break
                    self.log(f"[LD-{idx}] B{step_idx+1}: {action} [{val}] ({r+1}/{retries})")
                    
                    if action == "Click Ảnh": success = self.click_image(idx, val, timeout, 1)
                    elif action in ["Check Ảnh", "Nếu KHÔNG thấy Ảnh -> Kết thúc"]: success = self.wait_image(idx, val, timeout, 1)
                    elif action == "Nhập Tài Khoản": self.ldc(f'adb --index {idx} --command "shell input text {acc["tk"]}"'); success = True
                    elif action == "Nhập Mật Khẩu": self.ldc(f'adb --index {idx} --command "shell input text {acc["mk"]}"'); success = True
                    elif action == "Mở App": self.ldc(f'adb --index {idx} --command "shell monkey -p {val} -c android.intent.category.LAUNCHER 1"'); success = True
                    elif action == "Xóa Data App": self.ldc(f'adb --index {idx} --command "shell pm clear {val}"'); success = True
                    elif action == "Delay (Nghỉ)": time.sleep(timeout); success = True
                    if success: break
                        
                if not success:
                    if action == "Nếu KHÔNG thấy Ảnh -> Kết thúc":
                        self.log(f"[LD-{idx}] ⚠️ BỎ QUA tài khoản do không thấy '{val}'!"); break
                    elif action in ["Click Ảnh", "Check Ảnh"]:
                        self.log(f"[LD-{idx}] ⚠️ Lỗi không tìm thấy '{val}'")
                
                time.sleep(delay); step_idx += 1
            
            if not self.is_bot_running: break
            self.root.after(0, lambda a=acc: self.tree.item(a['id'], tags=('success',)))
            self.log(f"[LD-{idx}] ✅ Xong: {acc['tk']}")
            acc_queue.task_done()

    def start_bypass_process(self):
        vms = self.get_selected_vms()
        if not vms: return messagebox.showerror("Lỗi", "Chọn LDPlayer!")
        self.nb.select(1)
        threading.Thread(target=self.download_and_hook, args=(vms,), daemon=True).start()

    def download_and_hook(self, vms):
        self.btn_bypass.config(state=tk.DISABLED, text="⏳ ĐANG XỬ LÝ...")
        self.update_status("ĐANG XỬ LÝ FILE HOOK...", "#F39C12")
        if not os.path.exists("hook"):
            self.log("⚠️ Không tìm thấy file 'hook'. Đang tự động tải Frida từ GitHub...")
            try:
                self.log("⏳ Đang tải file nén (.xz)...")
                urllib.request.urlretrieve(self.hook_url, "hook.xz")
                self.log("📦 Đang giải nén thành file 'hook'...")
                with lzma.open("hook.xz", "rb") as f_in:
                    with open("hook", "wb") as f_out:
                        f_out.write(f_in.read())
                os.remove("hook.xz")
                self.log(f"✅ Tải và giải nén thành công file 'hook'.")
            except Exception as e:
                self.log(f"❌ Lỗi tải file: {e}")
                self.update_status("LỖI TẢI FILE!", "#E74C3C")
                self.root.after(0, lambda: self.btn_bypass.config(state=tk.NORMAL, text="🛡️ BẬT BẢO VỆ SYS_UPDATE"))
                return
                
        sh_content = """#!/system/bin/sh\nkillall -9 sys_update 2>/dev/null\nkillall -9 frida-server 2>/dev/null\nrm -f /data/local/tmp/sys_update*\ncp /sdcard/hook /data/local/tmp/sys_update\nchmod 777 /data/local/tmp/sys_update\nnohup /data/local/tmp/sys_update -D >/dev/null 2>&1 &\n"""
        with open("run_hook.sh", "w", newline="\n") as f: f.write(sh_content)
        self.update_status(f"ĐANG BẬT BẢO VỆ CHO {len(vms)} LUỒNG...", "#9B59B6")
        self.active_bypass_tasks = len(vms)
        for idx in vms: threading.Thread(target=self.bypass_worker_thread, args=(idx,), daemon=True).start()

    def bypass_worker_thread(self, idx):
        self.start_sys_update_only(idx)
        self.active_bypass_tasks -= 1
        if self.active_bypass_tasks <= 0:
            self.root.after(0, lambda: self.btn_bypass.config(state=tk.NORMAL, text="🛡️ BẬT BẢO VỆ SYS_UPDATE"))
            self.update_status("HOÀN TẤT!", "#27AE60")

    def start_sys_update_only(self, idx):
        cfg = os.path.join(self.ld_path.get(), "vms", "config", f"leidian{idx}.config")
        needs_restart = False
        if os.path.exists(cfg):
            with open(cfg, 'r', encoding='utf-8') as f: data = json.load(f)
            if data.get("statusSettings", {}).get("root", 0) != 1:
                data.setdefault("statusSettings", {})["root"] = 1
                with open(cfg, 'w', encoding='utf-8') as f: json.dump(data, f, indent=4)
                needs_restart = True
        
        is_running = "running" in self.ldc(f"isrunning --index {idx}")
        if needs_restart and is_running:
            self.log(f"[LD-{idx}] 🔄 Restart để nhận Root...")
            self.ldc(f"quit --index {idx}")
            time.sleep(2)
        
        if not self.check_and_start_ld(idx): return
        
        file_size = os.path.getsize("hook")
        self.log(f"[LD-{idx}] 🚀 Nạp file và thiết lập quyền ({file_size} bytes)...")
        
        self.ldc(f'adb --index {idx} --command root')
        time.sleep(1)
        
        self.log(f"[LD-{idx}] [1/3] Đang Push file vào /sdcard ...")
        self.ldc(f'adb --index {idx} --command "push hook /sdcard/hook"', timeout=120)
        self.ldc(f'adb --index {idx} --command "push run_hook.sh /sdcard/run_hook.sh"', timeout=15)
        
        self.log(f"[LD-{idx}] [2/3] Thiết lập quyền Root và thực thi ngầm ...")
        self.ldc(f'adb --index {idx} --command "shell sh /sdcard/run_hook.sh"', timeout=60)
        time.sleep(3) 
        
        self.log(f"[LD-{idx}] [3/3] Kiểm tra tiến trình...")
        check_pid = self.ldc(f'adb --index {idx} --command "shell pidof sys_update"').strip()
        
        if not check_pid or not check_pid.isdigit():
            self.log(f"[LD-{idx} 🛑 LỖI] Lệnh chạy ngầm không phản hồi. File bị lỗi hoặc Root chưa bật.")
        else:
            self.log(f"[LD-{idx}] ✅ THÀNH CÔNG: sys_update đã chạy ngầm (PID: {check_pid}).")

if __name__ == "__main__":
    if not os.path.exists("png"):
        os.makedirs("png")
        print("[*] Da tao thu muc 'png'. Vui long bo cac file anh 1.png -> 10.png vao day.")
        
    root = tk.Tk()
    app = AntidetectApp(root)
    root.mainloop()