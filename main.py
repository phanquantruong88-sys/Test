import os
import json
import random
import time
import subprocess
import threading
import urllib.request
import lzma
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import string
import re
import cv2
import numpy as np
from PIL import Image, ImageTk

class AntidetectApp:
    def __init__(self, root):
        self.root = root
        self.root.title("THSOFT Pro - Liên Quân Auto & Bypass (V76 Hard Clear)")
        self.root.geometry("1150x850")
        
        self.bg_color = "#1E2024"
        self.panel_color = "#2B2F36"
        self.accent_color = "#3498DB"
        self.text_color = "#FFFFFF"
        self.root.configure(bg=self.bg_color)

        self.ld_path = tk.StringVar(value=r"C:\LDPlayer\LDPlayer9")
        
        self.vars = {k: tk.StringVar() for k in [
            "manufacturer", "name", "brand", "code", "device", "soc_name", "soc_model", "soc_manu", "platform", "hw_cpu", "cpu", 
            "acceleration", "build_id", "version_inc", "date", "sec_patch", "fingerprint", "characteristics",
            "operator_name", "phone_number", "imsi", "sim_serial", "imei", "android_id", "mac_address",
            "package_name"
        ]}
        self.vars["package_name"].set("com.garena.game.kgvn") 

        self.profiles_data = self.get_profiles()
        self.device_names = [p["name"] for p in self.profiles_data]

        self.is_bot_running = False
        self.start_time = 0
        self.accounts = []
        self.file_name = "accounts.txt"
        
        self.current_cv_image = None
        self.photo_image = None
        self.scale_ratio_x = 1.0
        self.scale_ratio_y = 1.0
        self.rect = None
        self.start_x = None
        self.start_y = None
        self.target_image_to_replace = None 
        self.thumb_images = {}

        self.setup_styles()
        self.build_ui()
        self.load_vms()
        self.load_accounts()
        
        if self.device_names:
            self.vars["name"].set(self.device_names[0])
            self.on_device_select(None)

        self.update_timer()

    def get_profiles(self):
        # DANH SÁCH 50+ ĐIỆN THOẠI CHUẨN XÁC
        devices = [
            ("Samsung", "Galaxy S24 Ultra", "Snapdragon 8 Gen 3"),
            ("Xiaomi", "Xiaomi 14 Ultra", "Snapdragon 8 Gen 3"),
            ("Vivo", "X100 Pro", "Dimensity 9300"),
            ("Samsung", "Galaxy A12", "Helio P35"),
            ("Samsung", "Galaxy A13", "Exynos 850"),
            ("Samsung", "Galaxy A14", "Dimensity 700"),
            ("Samsung", "Galaxy A15", "Dimensity 6100+"),
            ("Samsung", "Galaxy A24", "Helio G99"),
            ("Samsung", "Galaxy A25", "Exynos 1280"),
            ("Samsung", "Galaxy A34", "Dimensity 1080"),
            ("Samsung", "Galaxy A73", "Snapdragon 778G"),
            ("Xiaomi", "Redmi 9", "Helio G80"),
            ("Xiaomi", "Redmi 10", "Helio G88"),
            ("Xiaomi", "Redmi 11 Prime", "Helio G99"),
            ("Xiaomi", "Redmi 12", "Helio G88"),
            ("Xiaomi", "Redmi 13", "Helio G91"),
            ("Xiaomi", "11 Lite 5G NE", "Snapdragon 778G"),
            ("Xiaomi", "12 Lite", "Snapdragon 778G"),
            ("Xiaomi", "13 Lite", "Snapdragon 7 Gen 1"),
            ("Xiaomi", "Civi 3", "Dimensity 8200"),
            ("Realme", "C25", "Helio G70"),
            ("Realme", "C35", "Unisoc T616"),
            ("Realme", "C55", "Helio G88"),
            ("Realme", "Narzo 50", "Helio G96"),
            ("Realme", "Narzo 60", "Dimensity 6020"),
            ("Vivo", "Y20", "Snapdragon 460"),
            ("Vivo", "Y33s", "Helio G80"),
            ("Vivo", "Y35", "Snapdragon 680"),
            ("Vivo", "Y36", "Snapdragon 680"),
            ("Vivo", "Y100", "Dimensity 900"),
            ("OPPO", "A54", "Helio P35"),
            ("OPPO", "A57", "Helio G35"),
            ("OPPO", "A76", "Snapdragon 680"),
            ("OPPO", "A77", "Dimensity 810"),
            ("OPPO", "A95", "Snapdragon 662"),
            ("Honor", "X7", "Snapdragon 680"),
            ("Honor", "X8", "Snapdragon 680"),
            ("Honor", "X9", "Snapdragon 695"),
            ("Honor", "X9b", "Snapdragon 6 Gen 1"),
            ("Huawei", "Nova 7", "Kirin 985"),
            ("Huawei", "Nova 9", "Snapdragon 778G 4G"),
            ("Huawei", "Nova 10", "Snapdragon 778G 4G"),
            ("Huawei", "Nova 11", "Snapdragon 778G 4G"),
            ("Nokia", "G20", "Helio G35"),
            ("Nokia", "G21", "Unisoc T606"),
            ("Nokia", "G42", "Snapdragon 480+"),
            ("Nokia", "X30", "Snapdragon 695"),
            ("Motorola", "G30", "Snapdragon 662"),
            ("Motorola", "G60", "Snapdragon 732G"),
            ("Motorola", "Edge 20", "Snapdragon 778G"),
            ("Motorola", "Edge 40", "Dimensity 8020"),
            ("OnePlus", "Nord N10", "Snapdragon 690"),
            ("OnePlus", "Nord CE 2", "Dimensity 900"),
            ("OnePlus", "Nord CE 3", "Snapdragon 782G"),
            ("OnePlus", "Nord 3", "Dimensity 9000")
        ]
        
        profs = []
        for manu, name, soc_name in devices:
            soc_manu = "Unknown"
            plat = "unknown"
            hw = "unknown"
            
            # Tự động parse thông số CPU
            if "Snapdragon" in soc_name:
                soc_manu, plat, hw = "Qualcomm", "qcom", "qcom"
            elif "Helio" in soc_name or "Dimensity" in soc_name:
                soc_manu, plat, hw = "MediaTek", "mt6893", "mt6893"
            elif "Exynos" in soc_name:
                soc_manu, plat, hw = "Samsung", "exynos", "exynos"
            elif "Kirin" in soc_name:
                soc_manu, plat, hw = "HiSilicon", "kirin", "kirin"
            elif "Unisoc" in soc_name:
                soc_manu, plat, hw = "Unisoc", "unisoc", "unisoc"
            
            code = name.replace(" ", "")
            soc_model = soc_name.replace(" ", "")
            
            v_inc = f"V816.{random.randint(1,9)}.{random.randint(0,9)}.0"
            bid = f"UKQ1.{random.randint(230000, 240000)}.001"
            fp = f"{manu}/{code}/{code}:14/{bid}/{v_inc}:user/release-keys"
            
            profs.append({
                "manufacturer": manu, "name": name, "brand": manu, "code": code, "device": code,
                "soc_manu": soc_manu, "soc_name": soc_name, "soc_model": soc_model, "platform": plat, "hw_cpu": hw, 
                "cpu": "arm64-v8a", "acceleration": "PVA521",
                "build_id": bid, "version_inc": v_inc, "date": "Mon Oct 28 14:00:00 CST 2024",
                "sec_patch": "2024-10-01", "fingerprint": fp, "characteristics": "default"
            })
        return profs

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
        style.configure('Treeview', background=self.panel_color, fieldbackground=self.panel_color, foreground=self.text_color, rowheight=30)
        style.configure('Treeview.Heading', background="#1E2024", foreground=self.accent_color, font=('Segoe UI', 10, 'bold'))
        style.configure("Vertical.TScrollbar", background=self.panel_color, bordercolor=self.bg_color, arrowcolor="white")

    def build_ui(self):
        header = ttk.Frame(self.root, padding=15); header.pack(fill=tk.X)
        ttk.Label(header, text="LDPlayer Path:").grid(row=0, column=0, sticky=tk.W, pady=5)
        tk.Entry(header, textvariable=self.ld_path, width=50, bg=self.panel_color, fg=self.text_color, font=('Segoe UI', 10), borderwidth=0).grid(row=0, column=1, padx=10, pady=5, ipady=4)
        
        self.vm_list = tk.Listbox(header, width=50, height=3, bg=self.panel_color, fg=self.text_color, selectbackground=self.accent_color, font=('Segoe UI', 10), borderwidth=0, exportselection=False)
        self.vm_list.grid(row=1, column=1, padx=10, pady=5)
        tk.Button(header, text="Làm mới máy ảo", command=self.load_vms, bg="#3A3F47", fg="white", font=('Segoe UI', 10, 'bold'), relief=tk.FLAT).grid(row=1, column=2, sticky=tk.N, pady=5)

        # GHIM CỨNG MỘC BẢN QUYỀN Ở GÓC PHẢI MÀN HÌNH
        watermark_text = "Dev: Phan Quan Trường\nDonate:\nKienLongBank\n24243939"
        lbl_watermark = tk.Label(self.root, text=watermark_text, bg=self.bg_color, fg="#F1C40F", font=('Consolas', 11, 'bold'), justify=tk.RIGHT)
        lbl_watermark.place(relx=0.98, rely=0.02, anchor='ne')

        self.nb = ttk.Notebook(self.root); self.nb.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        tabs = [
            (" 1: Changer Info ", self.tab_changer), 
            (" 2: Bypass ", self.tab_bypass),
            (" 3: Kết Quả ", self.tab_result),
            (" 4: Auto Đăng Nhập Garena ", self.tab_autologin),
            (" 5: Tiện Ích Cắt Ảnh ", self.tab_crop)
        ]
        for text, func in tabs:
            frame = ttk.Frame(self.nb, style='Panel.TFrame')
            self.nb.add(frame, text=text); func(frame)

    def add_field(self, parent, label, key, r, c):
        ttk.Label(parent, text=label, style='Panel.TLabel').grid(row=r, column=c, sticky=tk.W, pady=(10, 2), padx=15)
        if key == "name":
            cb = ttk.Combobox(parent, textvariable=self.vars[key], values=self.device_names, width=43, font=('Segoe UI', 10))
            cb.grid(row=r+1, column=c, padx=15)
            cb.bind("<<ComboboxSelected>>", self.on_device_select)
        else:
            tk.Entry(parent, textvariable=self.vars[key], width=45, bg=self.bg_color, fg="white", font=('Segoe UI', 10), borderwidth=0).grid(row=r+1, column=c, padx=15, ipady=4)

    def tab_changer(self, p):
        fields = [("Hãng (Manufacturer):", "manufacturer", 0, 0), ("Model:", "name", 2, 0), ("Brand:", "brand", 4, 0), ("Code:", "code", 6, 0), ("IMEI:", "imei", 0, 1), ("MAC:", "mac_address", 2, 1), ("Android ID:", "android_id", 4, 1), ("Chip:", "soc_name", 6, 1)]
        for lbl, k, r, c in fields: self.add_field(p, lbl, k, r, c)
        f_btns = tk.Frame(p, bg=self.panel_color); f_btns.grid(row=8, column=0, columnspan=2, pady=30)
        tk.Button(f_btns, text="⇌ Random Nhanh", command=self.random_all, bg="#D68910", fg="white", font=('Segoe UI', 12, 'bold'), relief=tk.FLAT, padx=30, pady=10).pack(side=tk.LEFT, padx=15)
        tk.Button(f_btns, text="⚡ LƯU & ÉP THÔNG SỐ", command=self.run_apply_thread, bg="#27AE60", fg="white", font=('Segoe UI', 12, 'bold'), relief=tk.FLAT, padx=40, pady=10).pack(side=tk.LEFT, padx=15)

    def tab_bypass(self, p):
        ttk.Label(p, text="HỆ THỐNG BYPASS LIÊN QUÂN TỰ ĐỘNG", style='Panel.TLabel', font=('Segoe UI', 18, 'bold'), foreground="#E74C3C").pack(pady=(60, 20))
        ttk.Label(p, text="(Đã tích hợp Hook Tàng Hình - Fileless Execution)", style='Panel.TLabel', foreground="#BDC3C7").pack(pady=5)
        
        ttk.Label(p, text="Package Name (Mặc định Liên Quân):", style='Panel.TLabel').pack(pady=(20, 2))
        tk.Entry(p, textvariable=self.vars["package_name"], width=40, bg=self.bg_color, fg="white", font=('Segoe UI', 12), justify=tk.CENTER, borderwidth=0).pack(ipady=8, pady=5)
        
        tk.Button(p, text="☠️ 1-CLICK: THIẾT LẬP BYPASS TÀNG HÌNH", command=self.auto_Hook_everything, bg="#C0392B", fg="white", font=('Segoe UI', 16, 'bold'), relief=tk.FLAT, padx=60, pady=20).pack(pady=30)

    def tab_result(self, p):
        top_f = tk.Frame(p, bg=self.panel_color); top_f.pack(fill=tk.X, pady=10)
        self.lbl_status = ttk.Label(top_f, text="TRẠNG THÁI: ĐANG CHỜ LỆNH...", style='Panel.TLabel', font=('Segoe UI', 16, 'bold'), foreground="#F1C40F")
        self.lbl_status.pack(side=tk.LEFT, padx=20)
        
        # NÚT XÓA LOG
        btn_clear = tk.Button(top_f, text="🗑 XÓA LOG", command=self.clear_log, bg="#E74C3C", fg="white", font=('Segoe UI', 10, 'bold'), relief=tk.FLAT, padx=10, pady=2)
        btn_clear.pack(side=tk.RIGHT, padx=20)

        self.lbl_timer = ttk.Label(top_f, text="⏱ Thời gian: 0s", style='Panel.TLabel', font=('Segoe UI', 16, 'bold'), foreground="#3498DB")
        self.lbl_timer.pack(side=tk.RIGHT, padx=10)

        self.txt_log = tk.Text(p, bg="black", fg="#00FF00", font=("Consolas", 11), state=tk.DISABLED, borderwidth=0)
        self.txt_log.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

    def clear_log(self):
        self.txt_log.config(state=tk.NORMAL)
        self.txt_log.delete(1.0, tk.END)
        self.txt_log.config(state=tk.DISABLED)

    def tab_autologin(self, p):
        left_p = tk.Frame(p, bg=self.panel_color); left_p.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=15, pady=15)
        tk.Button(left_p, text="📁 NHẬP FILE TÀI KHOẢN", font=("Segoe UI", 11, "bold"), bg="#607D8B", fg="white", pady=10, command=self.import_txt).pack(fill=tk.X, pady=(0, 10))
        
        # BỔ SUNG THANH CUỘN (SCROLLBAR)
        tree_frame = tk.Frame(left_p, bg=self.panel_color)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tree_scroll = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        cols = ("stt", "tk", "mk")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=12, yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.tree.yview)
        
        self.tree.heading("stt", text="STT")
        self.tree.heading("tk", text="Tài Khoản")
        self.tree.heading("mk", text="Mật Khẩu")
        self.tree.column("stt", width=50, anchor=tk.CENTER)
        self.tree.column("tk", width=225)
        self.tree.column("mk", width=225)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # CẤU HÌNH THẺ MÀU CHO TÀI KHOẢN
        self.tree.tag_configure('success', background='#27AE60', foreground='white') 
        self.tree.tag_configure('failed', background='#C0392B', foreground='white')  
        
        right_p = tk.Frame(p, bg=self.panel_color); right_p.pack(side=tk.RIGHT, fill=tk.Y, padx=15, pady=15)
        self.btn_start = tk.Button(right_p, text="▶ CHẠY AUTO SIÊU TỐC", font=("Segoe UI", 14, "bold"), bg="#2980B9", fg="white", pady=20, width=20, command=self.start_auto)
        self.btn_start.pack(pady=(20, 20))
        
        self.btn_stop = tk.Button(right_p, text="⏹ DỪNG", font=("Segoe UI", 14, "bold"), bg="#7F8C8D", fg="white", pady=20, width=20, command=self.stop_auto, state=tk.DISABLED)
        self.btn_stop.pack()

        # NÚT ĐÁNH DẤU MÀU TÀI KHOẢN BẰNG TAY
        self.btn_mark = tk.Button(right_p, text="🟢 ĐÁNH DẤU ACC", font=("Segoe UI", 12, "bold"), bg="#27AE60", fg="white", pady=15, width=22, command=self.mark_account)
        self.btn_mark.pack(pady=(30, 0))

    # --- HÀM LƯU TÀI KHOẢN XUỐNG FILE TXT ---
    def save_accounts_file(self):
        try:
            with open(self.file_name, 'w', encoding='utf-8') as f:
                for acc in self.accounts:
                    status = acc[2] if acc[2] else ""
                    f.write(f"{acc[0]} {acc[1]} {status}\n".strip() + "\n")
        except Exception as e:
            self.log(f"Lỗi ghi file tài khoản: {e}")

    def mark_account(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showwarning("Nhắc nhở", "Bác chưa click chọn tài khoản nào để đánh dấu!")
        for item_id in sel:
            self.tree.item(item_id, tags=('success',))
            idx = self.tree.index(item_id)
            if idx < len(self.accounts):
                self.accounts[idx][2] = 'success'
        self.save_accounts_file()

    def tab_crop(self, p):
        self.canvas_frame = tk.Frame(p, bg="#111111"); self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(self.canvas_frame, bg="#222222", cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.img_panel = tk.Frame(p, width=250, bg=self.bg_color); self.img_panel.pack(side=tk.RIGHT, fill=tk.Y)
        ttk.Label(self.img_panel, text="MẪU NHẬN DIỆN", style='Panel.TLabel', background=self.bg_color).pack(pady=5)
        self.thumbs_frame = tk.Frame(self.img_panel, bg=self.bg_color); self.thumbs_frame.pack(fill=tk.BOTH, expand=True, padx=5)
        self.canvas.bind("<ButtonPress-1>", self.on_crop_start)
        self.canvas.bind("<B1-Motion>", self.on_crop_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_crop_end)
        self.refresh_thumbnails()

    # ==========================================
    # CÁC HÀM TIỆN ÍCH CHUNG
    # ==========================================
    def log(self, msg):
        self.root.after(0, lambda: (self.txt_log.config(state=tk.NORMAL), self.txt_log.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {msg}\n"), self.txt_log.see(tk.END), self.txt_log.config(state=tk.DISABLED)))

    def update_timer(self):
        if self.is_bot_running and self.start_time > 0:
            elapsed = int(time.time() - self.start_time)
            self.lbl_timer.config(text=f"⏱ Thời gian: {elapsed}s")
        self.root.after(1000, self.update_timer)

    def update_status(self, text, color):
        self.root.after(0, lambda: self.lbl_status.config(text=f"TRẠNG THÁI: {text}", foreground=color))

    def ldc(self, cmd_string, timeout=15):
        exe = os.path.join(self.ld_path.get(), "ldconsole.exe")
        proc = subprocess.Popen(f'"{exe}" {cmd_string}', shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try: out, _ = proc.communicate(timeout=timeout); return out.decode('utf-8', errors='ignore').strip()
        except: return ""

    def load_vms(self):
        self.vm_list.delete(0, tk.END)
        for l in self.ldc("list2").split('\n'):
            p = l.split(',')
            if len(p) >= 2: self.vm_list.insert(tk.END, f"{p[0]} - {p[1]}")
        if self.vm_list.size() > 0: self.vm_list.selection_set(0)

    def on_device_select(self, event):
        sel = self.vars["name"].get()
        for p in self.profiles_data:
            if p["name"] == sel:
                for k, v in p.items():
                    if k in self.vars: self.vars[k].set(v)
                break
        self.vars["android_id"].set(''.join(random.choices("0123456789abcdef", k=16)))
        self.vars["imei"].set(''.join(random.choices(string.digits, k=15)))
        self.vars["mac_address"].set(":".join(['{:02X}'.format(random.randint(0, 255)) for _ in range(6)]))

    def random_all(self):
        self.vars["name"].set(random.choice(self.device_names))
        self.on_device_select(None)

    # ==========================================
    # CHỨC NĂNG CẮT ẢNH (TAB 5)
    # ==========================================
    def get_screen_adb(self, idx):
        self.ldc(f"adb --index {idx} --command \"shell screencap -p /sdcard/s.png\"", timeout=3)
        self.ldc(f"adb --index {idx} --command \"pull /sdcard/s.png temp.png\"", timeout=3)
        return cv2.imread('temp.png') if os.path.exists('temp.png') else None

    def refresh_thumbnails(self):
        for w in self.thumbs_frame.winfo_children(): w.destroy()
        r, c = 0, 0
        for i in range(1, 12):
            name = f"{i}.png"; path = os.path.join("png", name)
            f = tk.Frame(self.thumbs_frame, bg="#3A3F47", bd=1); f.grid(row=r, column=c, padx=5, pady=5)
            if os.path.exists(path):
                img = Image.open(path); img.thumbnail((60, 60))
                tk_img = ImageTk.PhotoImage(img); self.thumb_images[name] = tk_img
                tk.Button(f, image=tk_img, bg="#2B2F36", command=lambda n=name: self.start_capture(n)).pack()
            else:
                tk.Button(f, text=f"Cắt\n{name}", width=7, height=3, bg="#E74C3C", fg="white", font=('Arial', 8, 'bold'), command=lambda n=name: self.start_capture(n)).pack()
            c += 1
            if c > 1: c = 0; r += 1

    def start_capture(self, name):
        sel = self.vm_list.curselection()
        if not sel: return messagebox.showerror("Lỗi", "Vui lòng chọn máy ảo ở mục Changer Info!")
        idx = self.vm_list.get(sel[0]).split('-')[0].strip()
        self.target_image_to_replace = name
        self.log(f"[*] Đang lấy ảnh màn hình để cắt {name}...")
        img = self.get_screen_adb(idx)
        if img is not None:
            self.current_cv_image = img
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(img_rgb)
            img_h, img_w = img.shape[:2]
            max_w, max_h = 750, 600
            scale = min(max_w / img_w, max_h / img_h)
            new_w, new_h = int(img_w * scale), int(img_h * scale)
            pil = pil.resize((new_w, new_h), Image.Resampling.LANCZOS)
            self.scale_ratio_x, self.scale_ratio_y = img_w / new_w, img_h / new_h
            self.photo_image = ImageTk.PhotoImage(pil)
            self.canvas.delete("all")
            self.canvas.create_image(0, 0, anchor="nw", image=self.photo_image)
            self.canvas.create_text(new_w // 2, 25, text=f"KÉO THẢ CHUỘT ĐỂ CẮT: {name}", fill="yellow", font=("Arial", 14, "bold"))
        else: self.log("[LỖI] Không thể chụp ảnh giả lập.")

    def on_crop_start(self, e):
        self.start_x, self.start_y = e.x, e.y
        if self.rect: self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(e.x, e.y, e.x, e.y, outline='red', width=2)

    def on_crop_drag(self, e):
        self.canvas.coords(self.rect, self.start_x, self.start_y, e.x, e.y)

    def on_crop_end(self, e):
        if not self.target_image_to_replace or self.current_cv_image is None: return
        x1, y1 = int(min(self.start_x, e.x)*self.scale_ratio_x), int(min(self.start_y, e.y)*self.scale_ratio_y)
        x2, y2 = int(max(self.start_x, e.x)*self.scale_ratio_x), int(max(self.start_y, e.y)*self.scale_ratio_y)
        if x2 - x1 > 5 and y2 - y1 > 5:
            img_h, img_w = self.current_cv_image.shape[:2]
            x1, x2 = max(0, min(x1, img_w)), max(0, min(x2, img_w))
            y1, y2 = max(0, min(y1, img_h)), max(0, min(y2, img_h))
            crop = self.current_cv_image[y1:y2, x1:x2]
            if crop.size > 0:
                cv2.imwrite(os.path.join("png", self.target_image_to_replace), crop)
                self.log(f"[*] Cắt thành công {self.target_image_to_replace}")
                self.target_image_to_replace = None
                self.refresh_thumbnails()

    # ==========================================
    # AUTO ĐĂNG NHẬP (TAB 4) VÀ LOGIC CLICK LOOP MỚI
    # ==========================================
    def import_txt(self):
        file_path = filedialog.askopenfilename(title="Chọn file TXT", filetypes=(("Text files", "*.txt"), ("All files", "*.*")))
        if file_path:
            count = 0
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            tk_val, mk_val = parts[0], parts[1]
                            status = parts[2] if len(parts) > 2 else ""
                            # Kiểm tra tránh trùng lặp
                            if not any(acc[0] == tk_val for acc in self.accounts):
                                self.accounts.append([tk_val, mk_val, status])
                                stt = len(self.accounts) 
                                item_id = self.tree.insert("", tk.END, values=(stt, tk_val, mk_val))
                                if status:
                                    self.tree.item(item_id, tags=(status,))
                                count += 1
                if count > 0:
                    self.save_accounts_file()
                    self.log(f"=> Nhập thành công {count} tài khoản!")
            except Exception as e: self.log(f"Lỗi nhập file: {e}")

    def load_accounts(self):
        """Hàm đọc file TXT lúc khởi động và giữ lại màu đã đánh dấu"""
        if os.path.exists(self.file_name):
            try:
                with open(self.file_name, 'r', encoding='utf-8') as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            tk_val, mk_val = parts[0], parts[1]
                            status = parts[2] if len(parts) > 2 else ""
                            self.accounts.append([tk_val, mk_val, status])
                            stt = len(self.accounts)
                            item_id = self.tree.insert("", tk.END, values=(stt, tk_val, mk_val))
                            if status:
                                self.tree.item(item_id, tags=(status,))
            except Exception as e:
                self.log(f"Lỗi đọc file: {e}")

    def click_adb(self, idx, x, y):
        exe = os.path.join(self.ld_path.get(), "ldconsole.exe")
        subprocess.Popen(f'"{exe}" adb --index {idx} --command "shell input tap {x} {y}"', shell=True)

    def find_img(self, screen, name):
        path = f"png/{name}"
        if not os.path.exists(path): return None
        temp = cv2.imread(path)
        res = cv2.matchTemplate(screen, temp, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        if max_val >= 0.82:
            return (max_loc[0] + temp.shape[1]//2, max_loc[1] + temp.shape[0]//2)
        return None

    def set_account_status(self, item_id, status):
        """Hàm tự bôi màu cho tài khoản khi Auto chạy xong và lưu xuống File"""
        def update():
            self.tree.item(item_id, tags=(status,))
            idx = self.tree.index(item_id)
            if idx < len(self.accounts):
                self.accounts[idx][2] = status
                self.save_accounts_file()
        self.root.after(0, update)

    def robust_click_verify(self, idx, click_img, verify_img, retries=3):
        for i in range(retries):
            if not self.is_bot_running: return False
            screen = self.get_screen_adb(idx)
            pos_click = self.find_img(screen, click_img)
            
            if pos_click:
                self.click_adb(idx, pos_click[0], pos_click[1])
                self.log(f"-> Đã click {click_img}. Chờ check {verify_img}...")
                time.sleep(1.0) 
                
                screen_verify = self.get_screen_adb(idx)
                if self.find_img(screen_verify, verify_img): 
                    self.log(f"-> Thấy {verify_img}! Tiếp tục...")
                    return True
                else:
                    self.log(f"-> Không thấy {verify_img}. Vòng lại tìm {click_img} (Lần {i+1}/{retries})")
            time.sleep(0.5)
            
        self.update_status(f"THẤT BẠI - CHỤP LẠI {verify_img}", "#E74C3C")
        self.log(f"[LỖI ĐỎ] Không qua được bước tìm {verify_img}. Vui lòng sang Tab 5 chụp lại ảnh!")
        return False

    def wait_for_img(self, idx, img_name, max_retries=15, delay=1): 
        for i in range(max_retries):
            if not self.is_bot_running: return False
            screen = self.get_screen_adb(idx)
            if screen is not None and self.find_img(screen, img_name):
                return True
            time.sleep(delay)
        return False

    def start_auto(self):
        sel_vm = self.vm_list.curselection()
        if not sel_vm: return messagebox.showerror("Lỗi", "Vui lòng chọn máy ảo!")
        idx = self.vm_list.get(sel_vm[0]).split('-')[0].strip()

        sel_acc = self.tree.selection()
        if not sel_acc: return messagebox.showerror("Lỗi", "Vui lòng click chọn 1 tài khoản trong danh sách!")
        item_id = sel_acc[0]
        v = self.tree.item(item_id, "values")
        
        self.is_bot_running = True
        self.start_time = time.time()
        self.btn_start.config(state=tk.DISABLED); self.btn_stop.config(state=tk.NORMAL)
        self.nb.select(2) 
        self.update_status("ĐANG CHẠY AUTO...", "#3498DB")
        threading.Thread(target=self.bot_loop, args=(item_id, v[1], v[2], idx), daemon=True).start()

    def stop_auto(self):
        self.is_bot_running = False
        self.btn_start.config(state=tk.NORMAL); self.btn_stop.config(state=tk.DISABLED)
        self.update_status("ĐÃ DỪNG LẠI", "#95A5A6")
        self.log("[*] Đã yêu cầu Dừng Auto.")

    def bot_loop(self, item_id, tk_val, mk_val, idx):
        self.log("=========================================")
        self.log(f"🚀 BẮT ĐẦU AUTO LOGIN: {tk_val}")
        exe = os.path.join(self.ld_path.get(), "ldconsole.exe")
        
        self.log("-> Đang đóng và xóa sạch dữ liệu Garena...")
        subprocess.Popen(f'"{exe}" adb --index {idx} --command "shell am force-stop com.garena.gaslite"', shell=True)
        time.sleep(0.5)
        subprocess.Popen(f'"{exe}" adb --index {idx} --command "shell pm clear com.garena.gaslite"', shell=True)
        time.sleep(1)
        
        self.log("-> Đang mở lại Garena...")
        subprocess.Popen(f'"{exe}" adb --index {idx} --command "shell monkey -p com.garena.gaslite 1"', shell=True)
        time.sleep(2)
        
        try:
            self.log("-> Đang check ảnh 1.png (Garena mở)...")
            if not self.wait_for_img(idx, "1.png", max_retries=30, delay=1):
                self.update_status("LỖI: KHÔNG THẤY 1.PNG", "#E74C3C")
                self.log("[LỖI] Chờ quá lâu không thấy app Garena mở (1.png).")
                self.set_account_status(item_id, 'failed')
                self.stop_auto(); return
                
            self.log("-> Có 1.png. Bắt đầu luồng click theo kịch bản...")
            
            if not self.robust_click_verify(idx, "2.png", "3.png", retries=3):
                self.set_account_status(item_id, 'failed')
                self.stop_auto(); return
                
            if not self.robust_click_verify(idx, "4.png", "5.png", retries=3):
                self.set_account_status(item_id, 'failed')
                self.stop_auto(); return
                
            self.log("-> Đã thấy 5.png. Tiến hành nhập Tài khoản/Mật khẩu...")
            screen = self.get_screen_adb(idx)
            pos6 = self.find_img(screen, "6.png")
            if pos6:
                self.click_adb(idx, pos6[0], pos6[1])
                time.sleep(0.5)
                self.ldc(f"adb --index {idx} --command \"shell input text {tk_val}\"")
                
            screen = self.get_screen_adb(idx)
            pos7 = self.find_img(screen, "7.png")
            if pos7:
                self.click_adb(idx, pos7[0], pos7[1])
                time.sleep(0.5)
                self.ldc(f"adb --index {idx} --command \"shell input text {mk_val}\"")
                subprocess.Popen(f'"{exe}" adb --index {idx} --command "shell input keyevent 66"', shell=True)
                
            self.log("-> Đã nhập xong TK/MK. Chờ xác thực...")
            
            login_ok = False
            for attempt in range(5):
                if not self.is_bot_running: return
                
                found_1 = False
                for _ in range(8): 
                    if not self.is_bot_running: return
                    screen = self.get_screen_adb(idx)
                    if screen is not None and self.find_img(screen, "1.png"):
                        found_1 = True
                        break
                    time.sleep(1)
                    
                if found_1:
                    login_ok = True
                    break
                else:
                    self.log(f"-> KHÔNG THẤY 1.png (Lần check thứ {attempt+1})! Quay lại click 5.png...")
                    screen = self.get_screen_adb(idx)
                    pos5 = self.find_img(screen, "5.png")
                    if pos5:
                        self.click_adb(idx, pos5[0], pos5[1])
                    time.sleep(2)

            if login_ok:
                self.log("-> Đăng nhập Garena thành công! Mở com.garena.game.kgvn...")
                subprocess.Popen(f'"{exe}" adb --index {idx} --command "shell monkey -p com.garena.game.kgvn 1"', shell=True)
                
                self.log("-> Đang vào game. Chờ check ảnh 8.png (Cách nhau 5s, tối đa 30 lần)...")
                found_8 = False
                for i in range(30):
                    if not self.is_bot_running: return
                    screen = self.get_screen_adb(idx)
                    if screen is not None and self.find_img(screen, "8.png"):
                        found_8 = True
                        break
                    time.sleep(5) 
                
                if found_8:
                    self.log("-> Thấy 8.png! Click 8.png và check 9.png...")
                    if self.robust_click_verify(idx, "8.png", "9.png", retries=3):
                        self.log("-> Thấy 9.png đúng! Click 10.png để chốt...")
                        for _ in range(3): 
                            screen = self.get_screen_adb(idx)
                            pos10 = self.find_img(screen, "10.png")
                            if pos10:
                                self.click_adb(idx, pos10[0], pos10[1])
                                self.update_status("THÀNH CÔNG RỰC RỠ!", "#2ECC71")
                                self.log("✅ CLICK 10.PNG THÀNH CÔNG! HẾT LUỒNG.")
                                # LƯU TRẠNG THÁI XANH LÁ
                                self.set_account_status(item_id, 'success')
                                self.stop_auto()
                                return
                            time.sleep(1)
                        
                        self.log("[LỖI] Đã qua 9 nhưng không tìm thấy 10.png để click.")
                        self.set_account_status(item_id, 'failed')
                        self.stop_auto()
                    else:
                        self.set_account_status(item_id, 'failed')
                        self.stop_auto()
                        return
                else:
                    self.update_status("LỖI KHÔNG MỞ ĐƯỢC LIÊN QUÂN", "#E74C3C")
                    self.log("[LỖI] Đã chờ 150s (30 x 5s) nhưng không thấy 8.png xuất hiện.")
                    self.set_account_status(item_id, 'failed')
                    self.stop_auto()
            else:
                self.update_status("THẤT BẠI - SAI MK HOẶC LỖI", "#E74C3C")
                self.log("[LỖI] Đã thử click 5.png và check 1.png nhiều lần nhưng vô vọng.")
                self.set_account_status(item_id, 'failed')
                self.stop_auto()
                
        except Exception as e: 
            self.log(f"[Lỗi Auto] {e}")
            self.set_account_status(item_id, 'failed')
            self.stop_auto()

    # ==========================================
    # CÁC HÀM BYPASS / CHANGER (PHIÊN BẢN TÀNG HÌNH FILELESS)
    # ==========================================
    def auto_Hook_everything(self):
        sel = self.vm_list.curselection()
        if not sel: return messagebox.showerror("Lỗi", "Chọn máy ảo!")
        idx = self.vm_list.get(sel[0]).split('-')[0].strip()
        
        self.nb.select(2)
        self.start_time = time.time()
        self.is_bot_running = True
        self.update_status("ĐANG TẠO MÔI TRƯỜNG TÀNG HÌNH...", "#9B59B6")
        
        def task():
            try:
                frida_version = subprocess.check_output("frida --version", shell=True).decode('utf-8').strip()
            except Exception:
                self.log("⚠️ Không tự động đọc được phiên bản PC, dùng mặc định 17.9.1")
                frida_version = "17.9.1"

            server_file = f"frida-server-{frida_version}"

            if not os.path.exists(server_file):
                self.log(f"🚀 Tải Frida Server v{frida_version}...")
                url = f"https://github.com/frida/frida/releases/download/{frida_version}/frida-server-{frida_version}-android-x86_64.xz"
                try:
                    urllib.request.urlretrieve(url, "server.xz")
                    with lzma.open("server.xz") as f_in:
                        with open(server_file, "wb") as f_out: f_out.write(f_in.read())
                    os.remove("server.xz")
                except Exception as e:
                    self.is_bot_running = False
                    self.update_status("LỖI TẢI SERVER", "#E74C3C")
                    self.log(f"Lỗi tải file: {e}")
                    return

            cfg = os.path.join(self.ld_path.get(), "vms", "config", f"leidian{idx}.config")
            if os.path.exists(cfg):
                with open(cfg, 'r', encoding='utf-8') as f: data = json.load(f)
                data.setdefault("statusSettings", {})["root"] = 1
                with open(cfg, 'w', encoding='utf-8') as f: json.dump(data, f, indent=4)
            
            random_name = "kworker_" + ''.join(random.choices(string.digits, k=4))
            
            self.ldc(f"adb --index {idx} --command \"shell su -c 'killall -9 sys_update'\"")
            self.ldc(f"adb --index {idx} --command \"shell su -c 'killall -9 frida-server'\"")
            self.ldc(f"adb --index {idx} --command \"shell su -c 'rm -f /data/local/tmp/sys_update*'\"")
            self.ldc(f"adb --index {idx} --command \"shell su -c 'rm -f /data/local/tmp/kworker_*'\"")
            
            self.log(f"🚀 Nạp Bypass Fileless... (Name: {random_name})")
            self.ldc(f"adb --index {idx} --command \"push {server_file} /data/local/tmp/{random_name}\"")
            self.ldc(f"adb --index {idx} --command \"shell su -c 'chmod 755 /data/local/tmp/{random_name}'\"")
            
            self.ldc(f"adb --index {idx} --command \"shell su -c '/data/local/tmp/{random_name} -D'\"")
            time.sleep(1)
            
            self.ldc(f"adb --index {idx} --command \"shell su -c 'rm -f /data/local/tmp/{random_name}'\"")
            
            self.update_status("BYPASS TÀNG HÌNH THÀNH CÔNG!", "#2ECC71")
            self.log("✅ HỆ THỐNG SẴN SÀNG: Server đã ẩn trên nền RAM. Tốc độ Click đã tối đa!")
            self.is_bot_running = False

        threading.Thread(target=task, daemon=True).start()

    def run_apply_thread(self):
        sel = self.vm_list.curselection()
        if not sel: return messagebox.showerror("Lỗi", "Vui lòng chọn máy ảo!")
        idx = self.vm_list.get(sel[0]).split('-')[0].strip()
        exp = {k: v.get() for k, v in self.vars.items()}
        self.nb.select(2)
        self.update_status("ĐANG LÀM SẠCH NỀN...", "#E67E22")
        threading.Thread(target=self.apply_task, args=(idx, exp), daemon=True).start()

    def apply_task(self, idx, exp):
        try:
            self.ldc(f"quit --index {idx}"); time.sleep(3)
            cfg_file = os.path.join(self.ld_path.get(), "vms", "config", f"leidian{idx}.config")
            if os.path.exists(cfg_file):
                with open(cfg_file, 'r', encoding='utf-8') as f: data = json.load(f)
                data.setdefault('propertySettings', {}).update({"phoneIMEI": exp['imei'], "macAddress": exp['mac_address'], "androidId": exp['android_id'], "manufacturer": exp['manufacturer'], "model": exp['name']})
                data.setdefault("statusSettings", {})["root"] = 1 
                with open(cfg_file, 'w', encoding='utf-8') as f: json.dump(data, f, indent=4)
            self.ldc(f"modify --index {idx} --manufacturer \"{exp['manufacturer']}\" --model \"{exp['name']}\"")
            self.ldc(f"launch --index {idx}"); time.sleep(20)

            patch_script = f"""#!/system/bin/sh
mount -o rw,remount /system 2>/dev/null
rm -rf /system/app/ldAppStore 2>/dev/null
rm -rf /system/app/ldnews 2>/dev/null
file="/system/build.prop"
patch_p() {{ grep -v "^$1=" "$file" > "$file.tmp" && echo "$1=$2" >> "$file.tmp" && cat "$file.tmp" > "$file"; }}
patch_p "ro.product.model" "{exp['name']}"
patch_p "ro.product.brand" "{exp['brand']}"
patch_p "ro.product.manufacturer" "{exp['manufacturer']}"
patch_p "ro.product.cpu.abi" "{exp['cpu']}"
patch_p "ro.product.cpu.abilist" "{exp['cpu']},armeabi-v7a,armeabi"
patch_p "ro.product.cpu.abilist32" "armeabi-v7a,armeabi"
patch_p "ro.product.cpu.abilist64" "{exp['cpu']}"
patch_p "ro.hardware.egl" "adreno"
patch_p "ro.hardware.vulkan" "adreno"
chmod 644 "$file"
"""
            with open("p.sh", "w", encoding="utf-8", newline='\n') as f: f.write(patch_script)
            self.ldc(f"adb --index {idx} --command \"push p.sh /data/local/tmp/p.sh\"")
            self.ldc(f"adb --index {idx} --command \"shell su -c 'sh /data/local/tmp/p.sh'\"")
            
            self.ldc(f"quit --index {idx}"); time.sleep(5)
            if os.path.exists(cfg_file):
                with open(cfg_file, 'r', encoding='utf-8') as f: data = json.load(f)
                data["statusSettings"]["root"] = 0 
                with open(cfg_file, 'w', encoding='utf-8') as f: json.dump(data, f, indent=4)
            self.ldc(f"launch --index {idx}"); time.sleep(15)
            
            self.update_status("SẴN SÀNG CHẠY!", "#2ECC71")
        except Exception as e: 
            self.update_status("LỖI ÉP NỀN", "#E74C3C")

if __name__ == "__main__":
    import sys
    root = tk.Tk(); app = AntidetectApp(root); root.mainloop()