import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import subprocess
import cv2
import numpy as np
import time
import os
import re
from PIL import Image, ImageTk

class AutoLoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Login Garena - Turbo Edition")
        self.root.geometry("1050x650") 
        self.root.resizable(False, False)

        self.is_running = False
        self.accounts = []
        self.file_name = "accounts.txt"
        self.selected_device = None

        # Biến hỗ trợ cắt ảnh
        self.current_cv_image = None
        self.photo_image = None
        self.scale_ratio_x = 1.0
        self.scale_ratio_y = 1.0
        self.rect = None
        self.start_x = None
        self.start_y = None
        self.target_image_to_replace = None 
        self.thumb_images = {}

        self.setup_ui()
        self.load_accounts()
        self.scan_devices()

    def setup_ui(self):
        left_frame = tk.Frame(self.root, width=350, padx=10, pady=10)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(left_frame, text="1. CHỌN THIẾT BỊ", font=("Arial", 10, "bold"), fg="blue").pack(anchor="w")
        dev_frame = tk.Frame(left_frame)
        dev_frame.pack(fill=tk.X, pady=(5, 10))
        self.combo_devices = ttk.Combobox(dev_frame, state="readonly")
        self.combo_devices.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Button(dev_frame, text="🔄 Quét", bg="#FF9800", fg="white", command=self.scan_devices).pack(side=tk.RIGHT)

        tk.Label(left_frame, text="2. QUẢN LÝ TÀI KHOẢN", font=("Arial", 10, "bold"), fg="blue").pack(anchor="w")
        tk.Button(left_frame, text="📁 TẢI FILE TXT (TK MK)", font=("Arial", 10, "bold"), bg="#607D8B", fg="white", pady=5, command=self.import_txt).pack(fill=tk.X, pady=(0, 5))

        columns = ("tk", "mk")
        self.tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=8)
        self.tree.heading("tk", text="Tài Khoản")
        self.tree.heading("mk", text="Mật Khẩu")
        self.tree.column("tk", width=140)
        self.tree.column("mk", width=140)
        self.tree.pack(fill=tk.X, pady=5)

        self.btn_start = tk.Button(left_frame, text="▶ CHẠY AUTO SIÊU TỐC", font=("Arial", 12, "bold"), bg="#2196F3", fg="white", pady=10, command=self.start_auto)
        self.btn_start.pack(fill=tk.X, pady=(15, 5))
        self.btn_stop = tk.Button(left_frame, text="⏹ DỪNG AUTO", font=("Arial", 12, "bold"), bg="#9E9E9E", fg="white", pady=10, command=self.stop_auto, state=tk.DISABLED)
        self.btn_stop.pack(fill=tk.X)

        right_frame = tk.Frame(self.root, padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.tab_log = tk.Frame(self.notebook)
        self.notebook.add(self.tab_log, text="📋 BẢNG LOG")
        self.txt_log = tk.Text(self.tab_log, bg="black", fg="#00FF00", font=("Consolas", 10), state=tk.DISABLED)
        self.txt_log.pack(fill=tk.BOTH, expand=True)

        self.tab_screen = tk.Frame(self.notebook)
        self.notebook.add(self.tab_screen, text="🖼️ CẮT TỌA ĐỘ")
        self.canvas_frame = tk.Frame(self.tab_screen)
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(self.canvas_frame, bg="#333333", cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.img_panel = tk.Frame(self.tab_screen, width=220, bg="#E0E0E0")
        self.img_panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.thumbs_frame = tk.Frame(self.img_panel, bg="#E0E0E0")
        self.thumbs_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<ButtonPress-1>", self.on_crop_start)
        self.canvas.bind("<B1-Motion>", self.on_crop_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_crop_end)
        self.refresh_thumbnails()

    def log(self, message):
        self.root.after(0, self._append_log, message)

    def _append_log(self, message):
        time_str = time.strftime("%H:%M:%S")
        self.txt_log.config(state=tk.NORMAL)
        self.txt_log.insert(tk.END, f"[{time_str}] {message}\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state=tk.DISABLED)

    def import_txt(self):
        file_path = filedialog.askopenfilename(title="Chọn file", filetypes=(("Text files", "*.txt"), ("All files", "*.*")))
        if file_path:
            count = 0
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        # Regex tìm 2 cụm chữ cách nhau bởi khoảng trắng
                        match = re.search(r'(\S+)\s+(\S+)', line.strip())
                        if match:
                            tk_val, mk_val = match.group(1), match.group(2)
                            if (tk_val, mk_val) not in self.accounts:
                                self.accounts.append((tk_val, mk_val))
                                self.tree.insert("", tk.END, values=(tk_val, mk_val))
                                count += 1
                if count > 0:
                    self.save_accounts()
                    self.log(f"=> Đã nhập thành công {count} tài khoản!")
                else:
                    self.log("=> [LỖI] File không đúng định dạng 'TK MK'")
            except Exception as e:
                self.log(f"Lỗi: {e}")

    def save_accounts(self):
        with open(self.file_name, 'w', encoding='utf-8') as f:
            for t, m in self.accounts: f.write(f"{t} {m}\n")

    def load_accounts(self):
        if os.path.exists(self.file_name):
            with open(self.file_name, 'r', encoding='utf-8') as f:
                for line in f:
                    m = re.search(r'(\S+)\s+(\S+)', line.strip())
                    if m:
                        self.accounts.append((m.group(1), m.group(2)))
                        self.tree.insert("", tk.END, values=(m.group(1), m.group(2)))

    def scan_devices(self):
        res = subprocess.run(['adb', 'devices'], capture_output=True, text=True, creationflags=0x08000000)
        devs = [l.split()[0] for l in res.stdout.strip().split('\n')[1:] if 'device' in l]
        self.combo_devices['values'] = devs
        if devs: self.combo_devices.current(0)

    def run_adb(self, args):
        return subprocess.run(['adb', '-s', self.selected_device] + args, capture_output=True, creationflags=0x08000000)

    def get_screen_adb(self):
        self.run_adb(['shell', 'screencap', '-p', '/sdcard/s.png'])
        self.run_adb(['pull', '/sdcard/s.png', 'temp.png'])
        return cv2.imread('temp.png') if os.path.exists('temp.png') else None

    # Logic cắt ảnh giữ nguyên từ bản trước... (hàm refresh_thumbnails, on_crop, etc.)
    def refresh_thumbnails(self):
        for w in self.thumbs_frame.winfo_children(): w.destroy()
        r, c = 0, 0
        for i in range(1, 12):
            name = f"{i}.png"
            path = os.path.join("png", name)
            f = tk.Frame(self.thumbs_frame, bg="white", bd=1); f.grid(row=r, column=c, padx=5, pady=5)
            if os.path.exists(path):
                img = Image.open(path); img.thumbnail((60, 60))
                tk_img = ImageTk.PhotoImage(img); self.thumb_images[name] = tk_img
                tk.Button(f, image=tk_img, command=lambda n=name: self.start_capture(n)).pack()
            else:
                tk.Button(f, text=f"Thêm\n{name}", width=7, command=lambda n=name: self.start_capture(n)).pack()
            c += 1
            if c > 1: c = 0; r += 1

    def start_capture(self, name):
        self.selected_device = self.combo_devices.get()
        if not self.selected_device: return
        self.target_image_to_replace = name
        img = self.get_screen_adb()
        if img is not None:
            self.current_cv_image = img
            self.notebook.select(self.tab_screen)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(img_rgb)
            w, h = 600, 500
            pil = pil.resize((w, h), Image.Resampling.LANCZOS)
            self.scale_ratio_x, self.scale_ratio_y = img.shape[1]/w, img.shape[0]/h
            self.photo_image = ImageTk.PhotoImage(pil)
            self.canvas.delete("all")
            self.canvas.create_image(0,0, anchor="nw", image=self.photo_image)
            self.canvas.create_text(300, 20, text=f"ĐANG CẮT CHO: {name}", fill="yellow", font=("Arial", 12, "bold"))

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
        if x2-x1 > 5:
            crop = self.current_cv_image[y1:y2, x1:x2]
            cv2.imwrite(os.path.join("png", self.target_image_to_replace), crop)
            self.log(f"Đã cập nhật ảnh {self.target_image_to_replace}")
            self.target_image_to_replace = None
            self.refresh_thumbnails()

    def start_auto(self):
        sel = self.tree.selection()
        if not sel: return
        self.selected_device = self.combo_devices.get()
        v = self.tree.item(sel[0], "values")
        self.is_running = True
        self.btn_start.config(state=tk.DISABLED); self.btn_stop.config(state=tk.NORMAL)
        self.notebook.select(self.tab_log)
        threading.Thread(target=self.bot_loop, args=(v[0], v[1]), daemon=True).start()

    def stop_auto(self):
        self.is_running = False
        self.btn_start.config(state=tk.NORMAL); self.btn_stop.config(state=tk.DISABLED)

    def bot_loop(self, tk_val, mk_val):
        start_time = time.time()
        self.log(f"🚀 BẮT ĐẦU TURBO AUTO: {tk_val}")
        self.run_adb(['shell', 'pm', 'clear', 'com.garena.gaslite'])
        self.run_adb(['shell', 'monkey', '-p', 'com.garena.gaslite', '1'])
        
        step = 0
        while self.is_running:
            elapsed = time.time() - start_time
            self.log(f"⏱ [{elapsed:.1f}s] Quét màn hình Bước {step}...")
            
            screen = self.get_screen_adb()
            if screen is None: continue

            # Logic tìm ảnh turbo
            try:
                if step == 0:
                    if self.find_and_click(screen, "2.png", "1.png"): step = 1
                    elif self.see(screen, "8.png"): step = 4
                elif step == 1:
                    if self.find_and_click(screen, "4.png", "3.png"): step = 4
                    elif self.find_and_click(screen, "5.png"): step = 2
                elif step == 2:
                    if self.find_and_click(screen, "6.png"): step = 3
                elif step == 3:
                    if self.find_and_click(screen, "7.png"): step = 4
                elif step == 4:
                    pos10 = self.find_img(screen, "10.png")
                    if pos10:
                        self.run_adb(['shell', 'input', 'tap', str(pos10[0]+100), str(pos10[1])])
                        step = 5; self.log("=> Nhập TK")
                    elif self.find_and_click(screen, "9.png"): step = 5
                elif step == 5:
                    self.run_adb(['shell', 'input', 'text', tk_val])
                    step = 6
                elif step == 6:
                    if self.find_and_click(screen, "11.png"): step = 7
                elif step == 7:
                    self.run_adb(['shell', 'input', 'text', mk_val])
                    self.run_adb(['shell', 'input', 'keyevent', '111'])
                    step = 8
                elif step == 8:
                    if self.find_and_click(screen, "8.png"):
                        self.log(f"✅ XONG! Tổng thời gian: {time.time()-start_time:.1f}s")
                        self.stop_auto(); break
            except: pass
            time.sleep(0.3) # Tốc độ quét cực nhanh

    def see(self, screen, name):
        return self.find_img(screen, name) is not None

    def find_and_click(self, screen, name, check_name=None):
        target = check_name if check_name else name
        pos = self.find_img(screen, target)
        if pos:
            # Nếu có check_name thì click name, không thì click chính nó
            click_pos = self.find_img(screen, name) if check_name else pos
            if click_pos:
                self.run_adb(['shell', 'input', 'tap', str(click_pos[0]), str(click_pos[1])])
                self.log(f"-> Click {name}")
                return True
        return False

    def find_img(self, screen, name):
        path = f"png/{name}"
        if not os.path.exists(path): return None
        temp = cv2.imread(path)
        res = cv2.matchTemplate(screen, temp, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        if max_val >= 0.82:
            return (max_loc[0] + temp.shape[1]//2, max_loc[1] + temp.shape[0]//2)
        return None

if __name__ == "__main__":
    if not os.path.exists("png"): os.makedirs("png")
    root = tk.Tk(); app = AutoLoginApp(root); root.mainloop()