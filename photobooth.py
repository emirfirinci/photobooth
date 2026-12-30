from datetime import datetime
import os
import random
import subprocess
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
from colorama import Fore, Style, init
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, ImageTk

init(autoreset=True)


class FotoKabiniPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Dijital Fotoğraf Kabini")
        self.root.geometry("1260x830")
        self.root.minsize(1060, 720)

        self.temalar = {
            "acik": {
                "bg_ana": "#F4F4F5",
                "bg_panel": "#FFFFFF",
                "bg_tuval": "#E4E4E7",
                "ayrac": "#D4D4D8",
                "yazi_ana": "#18181B",
                "yazi_alt": "#52525B",
                "vurgu_bg": "#18181B",
                "vurgu_hover": "#27272A",
                "vurgu_fg": "#FFFFFF",
                "btn_bg": "#E4E4E7",
                "btn_hover": "#D4D4D8",
                "btn_fg": "#18181B",
                "giris_bg": "#F4F4F5",
                "tema_metin": "Koyu Tema",
            },
            "koyu": {
                "bg_ana": "#0F0F11",
                "bg_panel": "#18181B",
                "bg_tuval": "#09090B",
                "ayrac": "#27272A",
                "yazi_ana": "#F4F4F5",
                "yazi_alt": "#A1A1AA",
                "vurgu_bg": "#F4F4F5",
                "vurgu_hover": "#D4D4D8",
                "vurgu_fg": "#09090B",
                "btn_bg": "#27272A",
                "btn_hover": "#3F3F46",
                "btn_fg": "#F4F4F5",
                "giris_bg": "#27272A",
                "tema_metin": "Açık Tema",
            },
        }
        self.aktif_tema = "koyu"

        # Kamera ve durum değişkenleri
        self.cap = None
        self.kamera_aktif = False
        self.son_kare_rgb = None
        self.cekilen_kareler = []
        self.son_cikti_img = None
        self.son_kayit_yolu = None
        self.tk_img = None
        self.geri_sayim_aktif = False
        self.baski_animasyonu_aktif = False
        self.yeniden_cek_index = None
        self.hedef_cekilecek = 4

        # Oturum galerisi
        self.galeri = []
        self.galeri_thumbs = []

        # Kullanıcı ayarları
        self.mod_var = tk.StringVar(value="4'lü Dikey Şerit")
        self.oran_var = tk.StringVar(value="4:3 (Klasik)")
        self.zoom_var = tk.DoubleVar(value=1.0)
        self.izgara_var = tk.BooleanVar(value=False)

        self.filtre_var = tk.StringVar(value="Normal")
        self.cerceve_var = tk.StringVar(value="Klasik Beyaz")
        self.sure_var = tk.IntVar(value=3)
        self.ayna_var = tk.BooleanVar(value=True)
        self.yumusat_var = tk.BooleanVar(value=False)
        self.tarih_var = tk.BooleanVar(value=True)
        self.exif_var = tk.BooleanVar(value=True)
        self.ozel_not_var = tk.StringVar(value="Dijital Fotoğraf Kabini")

        # Vintage analog efektler
        self.analog_tarih_var = tk.BooleanVar(value=True)
        self.ozel_tarih_var = tk.StringVar(value=datetime.now().strftime("'%y %m %d"))
        self.isik_sizma_var = tk.BooleanVar(value=True)
        self.film_dokusu_var = tk.BooleanVar(value=True)
        self.halation_var = tk.BooleanVar(value=False)
        self.kromatik_var = tk.BooleanVar(value=False)

        self.parlaklik_var = tk.DoubleVar(value=1.0)
        self.kontrast_var = tk.DoubleVar(value=1.0)
        self.doygunluk_var = tk.DoubleVar(value=1.0)
        self.ozel_cerceve_renk = "#FFFFFF"

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self._arayuz_olustur()
        self.temayi_uygula()
        self.kamera_baslat()
        self.root.protocol("WM_DELETE_WINDOW", self.kapat)

    def _modern_btn(self, parent, text, command, birincil=False, padx=10, pady=6):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9, "bold" if birincil else "normal"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        btn._birincil = birincil

        def on_enter(e):
            t = self.temalar[self.aktif_tema]
            btn.configure(bg=t["vurgu_hover"] if btn._birincil else t["btn_hover"])

        def on_leave(e):
            t = self.temalar[self.aktif_tema]
            btn.configure(bg=t["vurgu_bg"] if btn._birincil else t["btn_bg"])

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def _arayuz_olustur(self):
        self.butonlar = []
        self.filtre_butonlari = {}
        self.etiketler = []
        self.girisler = []
        self.checkler = []
        self.satir_frameler = []

        # === ÜST BAR ===
        self.ust_bar = tk.Frame(self.root, padx=20, pady=12)
        self.ust_bar.pack(fill="x")

        self.baslik_lbl = tk.Label(
            self.ust_bar, text="Dijital Fotoğraf Kabini", font=("Segoe UI", 14, "bold")
        )
        self.baslik_lbl.pack(side="left")

        self.tema_btn = self._modern_btn(self.ust_bar, "Açık Tema", self.tema_degistir, padx=12, pady=5)
        self.tema_btn.pack(side="right")

        self.klasor_btn = self._modern_btn(self.ust_bar, "Klasörde Göster", self.klasorde_goster, padx=12, pady=5)
        self.klasor_btn.pack(side="right", padx=(0, 8))

        self.pdf_btn = self._modern_btn(self.ust_bar, "PDF Kaydet", lambda: self.kaydet("pdf"), padx=12, pady=5)
        self.pdf_btn.pack(side="right", padx=(0, 8))

        self.png_btn = self._modern_btn(
            self.ust_bar, "PNG Kaydet (Ctrl+S)", lambda: self.kaydet("png"), birincil=True, padx=14, pady=5
        )
        self.png_btn.pack(side="right", padx=(0, 8))

        self.sans_btn = self._modern_btn(
            self.ust_bar, "Şansımı Dene", self.sansimi_dene, padx=12, pady=5
        )
        self.sans_btn.pack(side="right", padx=(0, 8))

        self.butonlar.extend([self.tema_btn, self.klasor_btn, self.pdf_btn, self.png_btn, self.sans_btn])

        self.ust_ayrac = tk.Frame(self.root, height=1)
        self.ust_ayrac.pack(fill="x")

        # === ANA GÖVDE ===
        self.govde = tk.Frame(self.root)
        self.govde.pack(fill="both", expand=True)

        # --- SOL PANEL (AYARLAR + GÖRÜNÜR KAYDIRMA ÇUBUĞU) ---
        self.sol_kap = tk.Frame(self.govde, width=320)
        self.sol_kap.pack(side="left", fill="y")
        self.sol_kap.pack_propagate(False)

        self.sol_canvas = tk.Canvas(self.sol_kap, highlightthickness=0, bd=0)
        self.sol_scroll = ttk.Scrollbar(
            self.sol_kap, orient="vertical", command=self.sol_canvas.yview, style="Modern.Vertical.TScrollbar"
        )
        self.sol_panel = tk.Frame(self.sol_canvas, padx=16, pady=12)

        self.sol_panel_id = self.sol_canvas.create_window((0, 0), window=self.sol_panel, anchor="nw", width=294)

        def _scroll_bolge_guncelle(_e=None):
            self.sol_canvas.configure(scrollregion=self.sol_canvas.bbox("all"))

        self.sol_panel.bind("<Configure>", _scroll_bolge_guncelle)
        self.sol_canvas.configure(yscrollcommand=self.sol_scroll.set)

        self.sol_scroll.pack(side="right", fill="y")
        self.sol_canvas.pack(side="left", fill="both", expand=True)

        # Fare imleci sol panelin neresinde olursa olsun tekerlekle kaydır
        def _sol_scroll_fare(event):
            x = self.root.winfo_pointerx() - self.sol_kap.winfo_rootx()
            y = self.root.winfo_pointery() - self.sol_kap.winfo_rooty()
            if 0 <= x <= self.sol_kap.winfo_width() and 0 <= y <= self.sol_kap.winfo_height():
                self.sol_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.root.bind_all("<MouseWheel>", _sol_scroll_fare)

        self.sol_ayrac = tk.Frame(self.govde, width=1)
        self.sol_ayrac.pack(side="left", fill="y")

        # 1) ÇEKİM VE KADRAJ AYARLARI
        self._bolum(self.sol_panel, "1. ÇEKİM VE KADRAJ")
        ttk.Combobox(
            self.sol_panel,
            textvariable=self.mod_var,
            values=["Tekli Fotoğraf", "4'lü Dikey Şerit", "2×2 Izgara (Grid)", "Çift Pozlama (Double Exposure)"],
            state="readonly",
            style="Modern.TCombobox",
        ).pack(fill="x", pady=(0, 6))

        self._etiket(self.sol_panel, "Kadraj Oranı:")
        ttk.Combobox(
            self.sol_panel,
            textvariable=self.oran_var,
            values=["4:3 (Klasik)", "1:1 (Kare / Polaroid)", "16:9 (Geniş)"],
            state="readonly",
            style="Modern.TCombobox",
        ).pack(fill="x", pady=(0, 6))

        self.lbl_zoom = self._slider_ekle("Dijital Zoom", self.zoom_var, 1.0, 2.0)

        self._etiket(self.sol_panel, "Geri Sayım (saniye):")
        ttk.Combobox(
            self.sol_panel,
            textvariable=self.sure_var,
            values=[0, 3, 5],
            state="readonly",
            style="Modern.TCombobox",
        ).pack(fill="x", pady=(0, 6))

        c_ayna = tk.Checkbutton(
            self.sol_panel, text="Ayna Modu (Yatay Çevir)", variable=self.ayna_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_ayna.pack(anchor="w", pady=(0, 2))

        c_izgara = tk.Checkbutton(
            self.sol_panel, text="Üçler Kuralı Izgarası (Hizalama)", variable=self.izgara_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_izgara.pack(anchor="w", pady=(0, 10))
        self.checkler.extend([c_ayna, c_izgara])

        # 2) HIZLI FİLTRE BUTONLARI (3×3 + Silent Hill) VE VINTAGE EFEKTLER
        self._bolum(self.sol_panel, "2. FİLTRE VE VINTAGE EFEKTLER")
        f_satir1 = tk.Frame(self.sol_panel)
        f_satir1.pack(fill="x", pady=(0, 4))
        f_satir2 = tk.Frame(self.sol_panel)
        f_satir2.pack(fill="x", pady=(0, 4))
        f_satir3 = tk.Frame(self.sol_panel)
        f_satir3.pack(fill="x", pady=(0, 4))
        f_satir4 = tk.Frame(self.sol_panel)
        f_satir4.pack(fill="x", pady=(0, 8))
        self.satir_frameler.extend([f_satir1, f_satir2, f_satir3, f_satir4])

        filtre_listesi = [
            ("Normal", f_satir1),
            ("Siyah-Beyaz", f_satir1),
            ("Noir", f_satir1),
            ("Sepya", f_satir2),
            ("Soğuk", f_satir2),
            ("Kontrast", f_satir2),
            ("Kodak Gold", f_satir3),
            ("Fuji Yeşil", f_satir3),
            ("Soluk", f_satir3),
            ("Silent Hill", f_satir4),
        ]
        for ad, hedef_satir in filtre_listesi:
            fb = tk.Button(
                hedef_satir,
                text=ad,
                command=lambda n=ad: self._filtre_sec(n),
                font=("Segoe UI", 8),
                relief="flat",
                bd=0,
                highlightthickness=0,
                pady=5,
                cursor="hand2",
            )
            fb.pack(side="left", expand=True, fill="x", padx=2)
            self.filtre_butonlari[ad] = fb

        c_yum = tk.Checkbutton(
            self.sol_panel, text="Portre Yumuşatma (Hafif)", variable=self.yumusat_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_yum.pack(anchor="w", pady=(2, 2))

        c_hal = tk.Checkbutton(
            self.sol_panel, text="Halation (Kırmızı Film Parlaması)", variable=self.halation_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_hal.pack(anchor="w", pady=(0, 2))

        c_kro = tk.Checkbutton(
            self.sol_panel, text="Kromatik Sapma (Retro Lens)", variable=self.kromatik_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_kro.pack(anchor="w", pady=(0, 2))

        c_isik = tk.Checkbutton(
            self.sol_panel, text="Rastgele Işık Sızması (Light Leak)", variable=self.isik_sizma_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_isik.pack(anchor="w", pady=(0, 2))

        c_film = tk.Checkbutton(
            self.sol_panel, text="Film Greni & Hafif Vinyet", variable=self.film_dokusu_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_film.pack(anchor="w", pady=(0, 2))

        c_at = tk.Checkbutton(
            self.sol_panel, text="Analog Turuncu Tarih Damgası", variable=self.analog_tarih_var,
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_at.pack(anchor="w", pady=(0, 4))

        self.checkler.extend([c_yum, c_hal, c_kro, c_isik, c_film, c_at])

        # Zaman Makinesi (Özel tarih girişi)
        self._etiket(self.sol_panel, "Zaman Makinesi (Özel Tarih):")
        e_tarih = tk.Entry(self.sol_panel, textvariable=self.ozel_tarih_var, font=("Segoe UI", 9), relief="flat", bd=4)
        e_tarih.pack(fill="x", pady=(0, 6))
        self.girisler.append(e_tarih)

        # Sliderlar + Canlı Değer Göstergeleri
        self.lbl_parlaklik = self._slider_ekle("Parlaklık", self.parlaklik_var, 0.4, 1.8)
        self.lbl_kontrast = self._slider_ekle("Kontrast", self.kontrast_var, 0.5, 2.0)
        self.lbl_doygunluk = self._slider_ekle("Doygunluk", self.doygunluk_var, 0.0, 1.8)

        btn_sifirla = self._modern_btn(self.sol_panel, "Ton Ayarlarını Sıfırla", self.ton_sifirla, pady=4)
        btn_sifirla.pack(fill="x", pady=(4, 12))
        self.butonlar.append(btn_sifirla)

        # 3) ÇERÇEVE VE YAZI
        self._bolum(self.sol_panel, "3. ÇERÇEVE VE BAŞLIK")
        cb_cerceve = ttk.Combobox(
            self.sol_panel,
            textvariable=self.cerceve_var,
            values=["Klasik Beyaz", "Polaroid", "Minimal Siyah", "Film Şeridi", "35mm Negatif", "Özel Renk", "Çerçevesiz"],
            state="readonly",
            style="Modern.TCombobox",
        )
        cb_cerceve.pack(fill="x", pady=(0, 6))
        cb_cerceve.bind("<<ComboboxSelected>>", self._cerceve_degisti)

        btn_renk = self._modern_btn(self.sol_panel, "Özel Çerçeve Rengi Seç", self.renk_sec, pady=4)
        btn_renk.pack(fill="x", pady=(0, 8))
        self.butonlar.append(btn_renk)

        self._etiket(self.sol_panel, "Alt Not / Etkinlik Başlığı:")
        e_not = tk.Entry(self.sol_panel, textvariable=self.ozel_not_var, font=("Segoe UI", 9), relief="flat", bd=5)
        e_not.pack(fill="x", pady=(0, 6))
        e_not.bind("<KeyRelease>", lambda e: self._cerceve_degisti(None))
        self.girisler.append(e_not)

        c_tarih = tk.Checkbutton(
            self.sol_panel, text="Çerçeveye Tarih & Saat Ekle", variable=self.tarih_var,
            command=lambda: self._cerceve_degisti(None),
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_tarih.pack(anchor="w", pady=(0, 2))

        c_exif = tk.Checkbutton(
            self.sol_panel, text="Otomatik Çekim Ayarları Damgası", variable=self.exif_var,
            command=lambda: self._cerceve_degisti(None),
            font=("Segoe UI", 8), relief="flat", bd=0, highlightthickness=0, cursor="hand2"
        )
        c_exif.pack(anchor="w", pady=(0, 12))
        self.checkler.extend([c_tarih, c_exif])

        # --- SAĞ PANEL (OTURUM GALERİSİ) ---
        self.sag_ayrac = tk.Frame(self.govde, width=1)
        self.sag_ayrac.pack(side="right", fill="y")

        self.sag_panel = tk.Frame(self.govde, width=185, padx=10, pady=12)
        self.sag_panel.pack(side="right", fill="y")
        self.sag_panel.pack_propagate(False)

        self._bolum(self.sag_panel, "OTURUM GALERİSİ")
        self.galeri_bos_lbl = tk.Label(self.sag_panel, text="Henüz çekim\nyapılmadı.", font=("Segoe UI", 8), justify="center")
        self.galeri_bos_lbl.pack(pady=16)

        self.galeri_liste = tk.Frame(self.sag_panel)
        self.galeri_liste.pack(fill="both", expand=True)

        # --- ORTA ALAN (KAMERA + ALT KONTROL BARI) ---
        self.orta_alan = tk.Frame(self.govde)
        self.orta_alan.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(self.orta_alan, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        self.sayac_lbl = tk.Label(
            self.canvas, text="", font=("Segoe UI", 68, "bold"), bg="#000000", fg="#FFFFFF"
        )

        # Çekim alt çubuğu
        self.kontrol_ayrac = tk.Frame(self.orta_alan, height=1)
        self.kontrol_ayrac.pack(fill="x")

        self.kontrol_bar = tk.Frame(self.orta_alan, padx=16, pady=10)
        self.kontrol_bar.pack(fill="x")

        self.ilerleme_lbl = tk.Label(self.kontrol_bar, text="", font=("Segoe UI", 12, "bold"))
        self.ilerleme_lbl.pack(side="left", padx=(4, 0))

        self.orta_btn_grup = tk.Frame(self.kontrol_bar)
        self.orta_btn_grup.pack(side="top")

        self.cek_btn = self._modern_btn(
            self.orta_btn_grup, "Fotoğraf Çek (Space)", self.cekim_baslat, birincil=True, padx=26, pady=10
        )
        self.cek_btn.pack(side="left")

        self.canli_btn = self._modern_btn(
            self.orta_btn_grup, "Canlı Kamera (R)", self.canliya_don, padx=16, pady=10
        )
        self.canli_btn.pack(side="left", padx=(10, 0))

        self.retake_frame = tk.Frame(self.kontrol_bar)
        self.retake_frame.pack(side="top", pady=(6, 0))

        self.butonlar.extend([self.cek_btn, self.canli_btn])

        # === ALT DURUM ÇUBUĞU ===
        self.alt_ayrac = tk.Frame(self.root, height=1)
        self.alt_ayrac.pack(fill="x")

        self.alt_bar = tk.Frame(self.root, padx=20, pady=7)
        self.alt_bar.pack(fill="x")

        self.durum_lbl = tk.Label(self.alt_bar, text="Kamera başlatılıyor...", font=("Segoe UI", 8))
        self.durum_lbl.pack(side="left")

        self.root.bind("<space>", self._kisayol_cek)
        self.root.bind("r", self._kisayol_canli)
        self.root.bind("R", self._kisayol_canli)
        self.root.bind("<Control-s>", lambda e: self.kaydet("png"))

    def _slider_ekle(self, baslik, var, mn, mx):
        ust = tk.Frame(self.sol_panel)
        ust.pack(fill="x", pady=(2, 0))
        self.satir_frameler.append(ust)

        l_ad = tk.Label(ust, text=f"{baslik}:", font=("Segoe UI", 8))
        l_ad.pack(side="left")
        l_val = tk.Label(ust, text=f"{var.get():.2f}x", font=("Segoe UI", 8, "bold"))
        l_val.pack(side="right")
        self.etiketler.extend([l_ad, l_val])

        def guncelle(_e):
            l_val.config(text=f"{var.get():.2f}x")

        s = ttk.Scale(self.sol_panel, from_=mn, to=mx, variable=var, command=guncelle)
        s.pack(fill="x", pady=(0, 5))
        return l_val

    def _filtre_sec(self, ad):
        self.filtre_var.set(ad)
        self._filtre_butonlarini_boya()

    def _filtre_butonlarini_boya(self):
        t = self.temalar[self.aktif_tema]
        secili = self.filtre_var.get()
        for ad, btn in self.filtre_butonlari.items():
            if ad == secili:
                if ad == "Silent Hill":
                    btn.configure(bg="#991B1B", fg="#FFFFFF", font=("Segoe UI", 8, "bold"))
                else:
                    btn.configure(bg=t["vurgu_bg"], fg=t["vurgu_fg"], font=("Segoe UI", 8, "bold"))
            else:
                if ad == "Silent Hill":
                    btn.configure(bg="#2B1212", fg="#FCA5A5", font=("Segoe UI", 8))
                else:
                    btn.configure(bg=t["btn_bg"], fg=t["btn_fg"], font=("Segoe UI", 8))

    def sansimi_dene(self):
        """Rastgele filtre, çerçeve, kadraj ve vintage efekt kombini seçer."""
        filtreler = list(self.filtre_butonlari.keys())
        cerceveler = ["Klasik Beyaz", "Polaroid", "Minimal Siyah", "Film Şeridi", "35mm Negatif"]
        oranlar = ["4:3 (Klasik)", "1:1 (Kare / Polaroid)", "16:9 (Geniş)"]

        sec_filtre = random.choice(filtreler)
        sec_cerceve = random.choice(cerceveler)
        sec_oran = random.choice(oranlar)

        self._filtre_sec(sec_filtre)
        self.cerceve_var.set(sec_cerceve)
        self.oran_var.set(sec_oran)
        self.isik_sizma_var.set(random.choice([True, False]))
        self.halation_var.set(random.choice([True, False]))
        self.kromatik_var.set(random.choice([True, False]))
        self.film_dokusu_var.set(True)

        yil = random.randint(1991, 2004) % 100
        ay = random.randint(1, 12)
        gun = random.randint(1, 28)
        self.ozel_tarih_var.set(f"'{yil:02d} {ay:02d} {gun:02d}")
        self.analog_tarih_var.set(True)

        self._cerceve_degisti(None)
        self.durum_lbl.config(
            text=f"Rastgele kombin: {sec_filtre} • {sec_cerceve} • {sec_oran} • {self.ozel_tarih_var.get()}"
        )

    def _kisayol_cek(self, event):
        if not isinstance(event.widget, tk.Entry):
            self.cekim_baslat()

    def _kisayol_canli(self, event):
        if not isinstance(event.widget, tk.Entry):
            self.canliya_don()

    def _bolum(self, parent, metin):
        lbl = tk.Label(parent, text=metin, font=("Segoe UI", 8, "bold"))
        lbl.pack(anchor="w", pady=(6, 4))
        self.etiketler.append(lbl)

    def _etiket(self, parent, metin):
        lbl = tk.Label(parent, text=metin, font=("Segoe UI", 8))
        lbl.pack(anchor="w", pady=(2, 2))
        self.etiketler.append(lbl)

    def tema_degistir(self):
        self.aktif_tema = "acik" if self.aktif_tema == "koyu" else "koyu"
        self.temayi_uygula()

    def temayi_uygula(self):
        t = self.temalar[self.aktif_tema]
        self.root.configure(bg=t["bg_ana"])
        self.ust_bar.configure(bg=t["bg_panel"])
        self.alt_bar.configure(bg=t["bg_panel"])
        self.govde.configure(bg=t["bg_ana"])
        self.orta_alan.configure(bg=t["bg_ana"])
        self.kontrol_bar.configure(bg=t["bg_panel"])
        self.orta_btn_grup.configure(bg=t["bg_panel"])
        self.retake_frame.configure(bg=t["bg_panel"])
        self.ilerleme_lbl.configure(bg=t["bg_panel"], fg=t["yazi_ana"])

        for w in (self.sol_kap, self.sol_canvas, self.sol_panel, self.sag_panel, self.galeri_liste):
            w.configure(bg=t["bg_panel"])
        for sf in self.satir_frameler:
            sf.configure(bg=t["bg_panel"])
        self.canvas.configure(bg=t["bg_tuval"])

        for ayrac in (self.ust_ayrac, self.alt_ayrac, self.sol_ayrac, self.sag_ayrac, self.kontrol_ayrac):
            ayrac.configure(bg=t["ayrac"])

        self.baslik_lbl.configure(bg=t["bg_panel"], fg=t["yazi_ana"])
        self.durum_lbl.configure(bg=t["bg_panel"], fg=t["yazi_alt"])
        self.galeri_bos_lbl.configure(bg=t["bg_panel"], fg=t["yazi_alt"])

        for lbl in self.etiketler:
            lbl.configure(bg=t["bg_panel"], fg=t["yazi_alt"])
        for g in self.girisler:
            g.configure(bg=t["giris_bg"], fg=t["yazi_ana"], insertbackground=t["yazi_ana"])
        for chk in self.checkler:
            chk.configure(
                bg=t["bg_panel"], fg=t["yazi_ana"],
                activebackground=t["bg_panel"], activeforeground=t["yazi_ana"],
                selectcolor=t["bg_ana"],
            )

        self.style.configure("Horizontal.TScale", background=t["bg_panel"], troughcolor=t["ayrac"])
        self.style.configure(
            "Modern.Vertical.TScrollbar",
            background=t["yazi_alt"],
            troughcolor=t["bg_panel"],
            bordercolor=t["bg_panel"],
            arrowcolor=t["yazi_ana"],
            width=12,
        )
        self.style.map(
            "Modern.Vertical.TScrollbar",
            background=[("active", t["yazi_ana"]), ("!disabled", t["yazi_alt"])],
        )
        self.style.configure(
            "Modern.TCombobox",
            fieldbackground=t["giris_bg"],
            background=t["btn_bg"],
            foreground=t["yazi_ana"],
            arrowcolor=t["yazi_ana"],
            bordercolor=t["ayrac"],
        )
        self.style.map(
            "Modern.TCombobox",
            fieldbackground=[("readonly", t["giris_bg"])],
            foreground=[("readonly", t["yazi_ana"])],
            selectbackground=[("readonly", t["giris_bg"])],
            selectforeground=[("readonly", t["yazi_ana"])],
        )

        self.root.option_add("*TCombobox*Listbox.background", t["bg_panel"])
        self.root.option_add("*TCombobox*Listbox.foreground", t["yazi_ana"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", t["vurgu_bg"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", t["vurgu_fg"])

        self.tema_btn.configure(text=t["tema_metin"])
        for btn in self.butonlar:
            if btn._birincil:
                btn.configure(bg=t["vurgu_bg"], fg=t["vurgu_fg"], activebackground=t["vurgu_hover"], activeforeground=t["vurgu_fg"])
            else:
                btn.configure(bg=t["btn_bg"], fg=t["btn_fg"], activebackground=t["btn_hover"], activeforeground=t["btn_fg"])

        self._filtre_butonlarini_boya()

    def ton_sifirla(self):
        self.parlaklik_var.set(1.0)
        self.kontrast_var.set(1.0)
        self.doygunluk_var.set(1.0)
        self.zoom_var.set(1.0)
        self.lbl_parlaklik.config(text="1.00x")
        self.lbl_kontrast.config(text="1.00x")
        self.lbl_doygunluk.config(text="1.00x")
        self.lbl_zoom.config(text="1.00x")
        self.yumusat_var.set(False)
        self.ozel_tarih_var.set(datetime.now().strftime("'%y %m %d"))
        self._filtre_sec("Normal")

    def renk_sec(self):
        secilen = colorchooser.askcolor(initialcolor=self.ozel_cerceve_renk, title="Çerçeve Rengi Seç")[1]
        if secilen:
            self.ozel_cerceve_renk = secilen
            self.cerceve_var.set("Özel Renk")
            self._cerceve_degisti(None)

    def _cerceve_degisti(self, _event):
        if not self.kamera_aktif and not self.baski_animasyonu_aktif and self.cekilen_kareler:
            kareler_islem = self.cekilen_kareler
            if self.mod_var.get() == "Çift Pozlama (Double Exposure)" and len(self.cekilen_kareler) == 2:
                kareler_islem = [Image.blend(self.cekilen_kareler[0], self.cekilen_kareler[1], alpha=0.5)]
            self.son_cikti_img = self._cercevele(kareler_islem)
            self._tuvale_goster(self.son_cikti_img)

    def kamera_baslat(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW if os.name == "nt" else 0)
        if not self.cap.isOpened():
            self.durum_lbl.config(text="Kamera açılamadı! Bağlantıyı ve kamera izinlerini kontrol edin.")
            print(f"{Fore.RED}[HATA]{Style.RESET_ALL} Kamera bulunamadı.")
            return
        self.kamera_aktif = True
        self.durum_lbl.config(text="Canlı kamera hazır — Çekim için 'Fotoğraf Çek' veya Space tuşuna basın.")
        self._kare_guncelle()

    def _kadraj_uygula(self, img_pil):
        w, h = img_pil.size
        secili_oran = self.oran_var.get()
        if secili_oran.startswith("1:1"):
            hedef_oran = 1.0
        elif secili_oran.startswith("16:9"):
            hedef_oran = 16.0 / 9.0
        else:
            hedef_oran = 4.0 / 3.0

        mevcut_oran = w / h
        if mevcut_oran > hedef_oran:
            yeni_w = int(h * hedef_oran)
            yeni_h = h
        else:
            yeni_w = w
            yeni_h = int(w / hedef_oran)

        z = max(1.0, float(self.zoom_var.get()))
        zoom_w = max(40, int(yeni_w / z))
        zoom_h = max(40, int(yeni_h / z))

        sol = (w - zoom_w) // 2
        ust = (h - zoom_h) // 2
        return img_pil.crop((sol, ust, sol + zoom_w, ust + zoom_h))

    def _efekt_uygula(self, frame_bgr):
        if self.yumusat_var.get():
            frame_bgr = cv2.bilateralFilter(frame_bgr, d=7, sigmaColor=55, sigmaSpace=55)

        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)

        img = self._kadraj_uygula(img)

        p = self.parlaklik_var.get()
        k = self.kontrast_var.get()
        d = self.doygunluk_var.get()
        if abs(p - 1.0) > 0.01:
            img = ImageEnhance.Brightness(img).enhance(p)
        if abs(k - 1.0) > 0.01:
            img = ImageEnhance.Contrast(img).enhance(k)
        if abs(d - 1.0) > 0.01:
            img = ImageEnhance.Color(img).enhance(d)

        f = self.filtre_var.get()
        if f == "Siyah-Beyaz":
            img = img.convert("L").convert("RGB")
        elif f == "Sepya":
            img = ImageOps.colorize(img.convert("L"), black="#2B1D14", white="#F5E6C8")
        elif f == "Soğuk":
            img = ImageOps.colorize(img.convert("L"), black="#0F172A", white="#E0F2FE")
        elif f == "Kontrast":
            img = ImageOps.autocontrast(img, cutoff=8)
        elif f == "Noir":
            img = img.convert("L")
            img = ImageEnhance.Contrast(img).enhance(1.55).convert("RGB")
        elif f == "Kodak Gold":
            arr = np.array(img, dtype=np.float32)
            arr[..., 0] = np.clip(arr[..., 0] * 1.12 + 8, 0, 255)
            arr[..., 1] = np.clip(arr[..., 1] * 1.05 + 4, 0, 255)
            arr[..., 2] = np.clip(arr[..., 2] * 0.86, 0, 255)
            img = Image.fromarray(arr.astype(np.uint8))
            img = ImageEnhance.Contrast(img).enhance(1.08)
        elif f == "Fuji Yeşil":
            arr = np.array(img, dtype=np.float32)
            arr[..., 0] = np.clip(arr[..., 0] * 0.94, 0, 255)
            arr[..., 1] = np.clip(arr[..., 1] * 1.07 + 4, 0, 255)
            arr[..., 2] = np.clip(arr[..., 2] * 1.04 + 2, 0, 255)
            img = Image.fromarray(arr.astype(np.uint8))
        elif f == "Soluk":
            arr = np.array(img, dtype=np.float32)
            arr = np.clip(arr * 0.82 + 28, 0, 255)
            img = Image.fromarray(arr.astype(np.uint8))
            img = ImageEnhance.Color(img).enhance(0.78)
        elif f == "Silent Hill":
            # autocontrast olmadan parlaklık ve kontrast slider'ına doğrudan tepki veren kırmızı portre
            gri = img.convert("L")
            gri = ImageEnhance.Contrast(gri).enhance(1.45)
            img = ImageOps.colorize(
                gri,
                black="#080101",
                mid="#991B1B",
                white="#FF8A80",
            )

        return img

    def _vintage_dokunus_uygula(self, img_pil):
        """Çekilen kareye kromatik sapma, halation, film greni/vinyet, ışık sızması ve özel turuncu tarih basar."""
        img = img_pil.convert("RGB")
        w, h = img.size

        # 1) Kromatik Sapma (Chromatic Aberration)
        if self.kromatik_var.get():
            arr = np.array(img)
            kayma = max(2, int(w * 0.004))
            yeni_arr = arr.copy()
            yeni_arr[:, kayma:, 0] = arr[:, :-kayma, 0]
            yeni_arr[:, :-kayma, 2] = arr[:, kayma:, 2]
            img = Image.fromarray(yeni_arr)

        # 2) Halation (Parlak alan kırmızı parlaması)
        if self.halation_var.get():
            arr = np.array(img, dtype=np.float32)
            parlaklik = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
            mask = np.clip((parlaklik - 195.0) / 60.0, 0.0, 1.0)
            kirmizi_katman = np.zeros_like(arr)
            kirmizi_katman[..., 0] = mask * 255.0
            kirmizi_katman[..., 1] = mask * 55.0
            kirmizi_katman[..., 2] = mask * 20.0
            k_img = Image.fromarray(np.clip(kirmizi_katman, 0, 255).astype(np.uint8))
            k_blur = k_img.filter(ImageFilter.GaussianBlur(radius=max(6, int(min(w, h) * 0.025))))
            b_arr = np.array(k_blur, dtype=np.float32)
            arr = np.clip(arr + b_arr * 0.55, 0, 255).astype(np.uint8)
            img = Image.fromarray(arr)

        # 3) Film Greni + Hafif Vinyet
        if self.film_dokusu_var.get():
            arr = np.array(img, dtype=np.float32)
            noise = np.random.normal(0, 7.5, arr.shape)
            arr = np.clip(arr + noise, 0, 255)
            y, x = np.ogrid[:h, :w]
            cx, cy = w / 2.0, h / 2.0
            dist = ((x - cx) ** 2 + (y - cy) ** 2) / (cx ** 2 + cy ** 2)
            vignette = np.clip(1.0 - 0.34 * dist, 0.62, 1.0)[..., np.newaxis]
            arr = np.clip(arr * vignette, 0, 255).astype(np.uint8)
            img = Image.fromarray(arr)

        # 4) Rastgele Işık Sızması (Light Leak)
        if self.isik_sizma_var.get():
            leak = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ldraw = ImageDraw.Draw(leak)
            renk_havuzu = [
                (255, 115, 25),
                (255, 65, 40),
                (255, 175, 55),
                (255, 140, 80),
            ]
            for _ in range(random.randint(1, 2)):
                renk = random.choice(renk_havuzu)
                alfa = random.randint(55, 105)
                taraf = random.choice(["sol", "sag", "kose_ust", "kose_alt"])
                if taraf == "sol":
                    ldraw.ellipse([-int(w * 0.25), -int(h * 0.1), int(w * 0.24), int(h * 1.1)], fill=(*renk, alfa))
                elif taraf == "sag":
                    ldraw.ellipse([int(w * 0.76), -int(h * 0.1), int(w * 1.25), int(h * 1.1)], fill=(*renk, alfa))
                elif taraf == "kose_ust":
                    ldraw.ellipse([int(w * 0.55), -int(h * 0.35), int(w * 1.3), int(h * 0.45)], fill=(*renk, alfa))
                else:
                    ldraw.ellipse([-int(w * 0.3), int(h * 0.55), int(w * 0.45), int(h * 1.35)], fill=(*renk, alfa))

            leak = leak.filter(ImageFilter.GaussianBlur(radius=max(18, int(min(w, h) * 0.085))))
            img = Image.alpha_composite(img.convert("RGBA"), leak).convert("RGB")

        # 5) Analog Turuncu Tarih (Zaman Makinesi)
        if self.analog_tarih_var.get():
            girilen_tarih = self.ozel_tarih_var.get().strip()
            tarih_str = girilen_tarih if girilen_tarih else datetime.now().strftime("'%y %m %d")
            font_boyut = max(16, int(min(w, h) * 0.055))
            try:
                font = ImageFont.truetype("consolab.ttf", font_boyut)
            except Exception:
                try:
                    font = ImageFont.truetype("arialbd.ttf", font_boyut)
                except Exception:
                    font = ImageFont.load_default()

            yazi_katman = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ydraw = ImageDraw.Draw(yazi_katman)
            bbox = ydraw.textbbox((0, 0), tarih_str, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx = w - tw - int(w * 0.05)
            ty = h - th - int(h * 0.05)

            ydraw.text((tx, ty), tarih_str, font=font, fill=(255, 110, 15, 220))
            glow = yazi_katman.filter(ImageFilter.GaussianBlur(radius=3))
            img = Image.alpha_composite(img.convert("RGBA"), glow)
            cdraw = ImageDraw.Draw(img)
            cdraw.text((tx, ty), tarih_str, font=font, fill=(255, 175, 45, 245))
            img = img.convert("RGB")

        return img

    def _kare_guncelle(self):
        if not self.kamera_aktif or self.cap is None:
            return
        ok, frame = self.cap.read()
        if ok:
            if self.ayna_var.get():
                frame = cv2.flip(frame, 1)
            img = self._efekt_uygula(frame)
            self.son_kare_rgb = img
            self._tuvale_goster(img, izgara_ciz=self.izgara_var.get())
        self.root.after(20, self._kare_guncelle)

    def _tuvale_goster(self, img_pil, izgara_ciz=False):
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 20 or ch < 20:
            return
        iw, ih = img_pil.size
        oran = min((cw - 32) / iw, (ch - 32) / ih)
        nw, nh = max(1, int(iw * oran)), max(1, int(ih * oran))
        gosterim = img_pil.resize((nw, nh), Image.Resampling.LANCZOS)
        self.tk_img = ImageTk.PhotoImage(gosterim)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, anchor="center", image=self.tk_img)

        if izgara_ciz:
            x0 = (cw - nw) // 2
            y0 = (ch - nh) // 2
            for i in (1, 2):
                lx = x0 + (nw * i) // 3
                ly = y0 + (nh * i) // 3
                self.canvas.create_line(lx, y0, lx, y0 + nh, fill="#FFFFFF", width=1, dash=(4, 4))
                self.canvas.create_line(x0, ly, x0 + nw, ly, fill="#FFFFFF", width=1, dash=(4, 4))

    def _flas_efekti(self):
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        flas = self.canvas.create_rectangle(0, 0, cw, ch, fill="#FFFFFF", outline="")
        self.root.after(90, lambda: self.canvas.delete(flas))

    def _ilerleme_guncelle(self):
        if not self.geri_sayim_aktif and not self.cekilen_kareler:
            self.ilerleme_lbl.config(text="")
            return
        dolu = len(self.cekilen_kareler)
        noktalar = ["●" if i < dolu else "○" for i in range(self.hedef_cekilecek)]
        self.ilerleme_lbl.config(text=" ".join(noktalar))

    def _retake_butonlarini_guncelle(self):
        for w in self.retake_frame.winfo_children():
            w.destroy()
        if (
            len(self.cekilen_kareler) > 1
            and self.mod_var.get() != "Çift Pozlama (Double Exposure)"
            and not self.kamera_aktif
            and not self.baski_animasyonu_aktif
        ):
            t = self.temalar[self.aktif_tema]
            lbl = tk.Label(self.retake_frame, text="Yeniden Çek:", font=("Segoe UI", 8), bg=t["bg_panel"], fg=t["yazi_alt"])
            lbl.pack(side="left", padx=(0, 6))
            for idx in range(len(self.cekilen_kareler)):
                b = self._modern_btn(
                    self.retake_frame, f"{idx + 1}. Kare", lambda i=idx: self.kare_yeniden_cek(i), padx=8, pady=4
                )
                b.configure(bg=t["btn_bg"], fg=t["btn_fg"])
                b.pack(side="left", padx=2)

    def kare_yeniden_cek(self, index):
        if self.cap is None or self.geri_sayim_aktif or self.baski_animasyonu_aktif:
            return
        self.yeniden_cek_index = index
        self.kamera_aktif = True
        self._kare_guncelle()
        self._geri_say_baslat()

    def cekim_baslat(self):
        if self.cap is None or self.geri_sayim_aktif or self.baski_animasyonu_aktif:
            return
        if not self.kamera_aktif:
            self.canliya_don()
        self.yeniden_cek_index = None
        self.cekilen_kareler.clear()
        self._retake_butonlarini_guncelle()
        mod = self.mod_var.get()
        if mod == "Tekli Fotoğraf":
            self.hedef_cekilecek = 1
        elif mod == "Çift Pozlama (Double Exposure)":
            self.hedef_cekilecek = 2
        else:
            self.hedef_cekilecek = 4
        self._geri_say_baslat()

    def _geri_say_baslat(self):
        sure = int(self.sure_var.get())
        self.geri_sayim_aktif = True
        self._ilerleme_guncelle()
        if sure > 0:
            self._geri_say(sure)
        else:
            self._fotograf_al()

    def _geri_say(self, n):
        if n > 0:
            self.sayac_lbl.config(text=f" {n} ")
            self.sayac_lbl.place(relx=0.5, rely=0.5, anchor="center")
            if self.yeniden_cek_index is not None:
                self.durum_lbl.config(text=f"{self.yeniden_cek_index + 1}. kare yeniden çekiliyor: {n}...")
            else:
                self.durum_lbl.config(
                    text=f"Kare {len(self.cekilen_kareler) + 1}/{self.hedef_cekilecek} — Hazırlanın: {n}..."
                )
            self.root.after(900, lambda: self._geri_say(n - 1))
        else:
            self.sayac_lbl.place_forget()
            self._fotograf_al()

    def _fotograf_al(self):
        if self.son_kare_rgb is None:
            self.geri_sayim_aktif = False
            return
        self._flas_efekti()
        yeni_kare = self._vintage_dokunus_uygula(self.son_kare_rgb.copy())

        if self.yeniden_cek_index is not None:
            self.cekilen_kareler[self.yeniden_cek_index] = yeni_kare
            self.yeniden_cek_index = None
            self.geri_sayim_aktif = False
            self._cekimi_bitir()
            return

        self.cekilen_kareler.append(yeni_kare)
        self._ilerleme_guncelle()
        print(f"{Fore.GREEN}[ÇEKİLDİ]{Style.RESET_ALL} Kare {len(self.cekilen_kareler)}/{self.hedef_cekilecek}")

        if len(self.cekilen_kareler) < self.hedef_cekilecek:
            self.root.after(700, self._geri_say_baslat)
        else:
            self.geri_sayim_aktif = False
            self._cekimi_bitir()

    def _cekimi_bitir(self):
        self.kamera_aktif = False
        mod = self.mod_var.get()

        if mod == "Çift Pozlama (Double Exposure)" and len(self.cekilen_kareler) == 2:
            birlesik = Image.blend(self.cekilen_kareler[0], self.cekilen_kareler[1], alpha=0.5)
            self.son_cikti_img = self._cercevele([birlesik])
            self._polaroid_gelisme_animasyonu(self.son_cikti_img)
        elif mod == "Tekli Fotoğraf":
            self.son_cikti_img = self._cercevele(self.cekilen_kareler)
            self._polaroid_gelisme_animasyonu(self.son_cikti_img)
        elif mod == "4'lü Dikey Şerit" and len(self.cekilen_kareler) == 4:
            self.son_cikti_img = self._cercevele(self.cekilen_kareler)
            self._baski_haznesi_animasyonu(self.son_cikti_img)
        else:
            self.son_cikti_img = self._cercevele(self.cekilen_kareler)
            self._tuvale_goster(self.son_cikti_img)
            self._galeriye_ekle(self.son_cikti_img)
            self._retake_butonlarini_guncelle()
            self.durum_lbl.config(text="Çekim tamamlandı! Kaydedebilir veya beğenmediğiniz kareyi yeniden çekebilirsiniz.")

    def _polaroid_gelisme_animasyonu(self, final_img):
        self.baski_animasyonu_aktif = True
        self.durum_lbl.config(text="Fotoğraf banyo ediliyor (Polaroid gelişme efekti)...")
        adimlar = 16

        def adim(i=0):
            if not self.baski_animasyonu_aktif:
                return
            if i > adimlar:
                self._animasyonu_tamamla(final_img)
                return
            t = i / adimlar
            kademe = ImageEnhance.Brightness(final_img).enhance(0.18 + 0.82 * t)
            kademe = ImageEnhance.Contrast(kademe).enhance(0.45 + 0.55 * t)
            kademe = ImageEnhance.Color(kademe).enhance(0.25 + 0.75 * t)
            self._tuvale_goster(kademe)
            self.root.after(85, lambda: adim(i + 1))

        adim(0)

    def _baski_haznesi_animasyonu(self, strip_img):
        self.baski_animasyonu_aktif = True
        self.durum_lbl.config(text="Fotoğraf şeridi hazneden yazdırılıyor...")
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 50 or ch < 50:
            self._animasyonu_tamamla(strip_img)
            return

        hazne_y = 48
        hedef_h = ch - hazne_y - 26
        oran = hedef_h / strip_img.height
        nw = max(1, int(strip_img.width * oran))
        nh = max(1, int(strip_img.height * oran))
        kucuk_serit = strip_img.resize((nw, nh), Image.Resampling.LANCZOS)

        hazne_w = nw + 56
        x0 = (cw - hazne_w) // 2
        x1 = x0 + hazne_w

        adim_listesi = []
        toplam_kare = 4
        duraklar = [int(nh * (i / toplam_kare)) for i in range(1, toplam_kare + 1)]
        mevcut_h = 0
        for hedef_kisim in duraklar:
            while mevcut_h < hedef_kisim:
                kalan = hedef_kisim - mevcut_h
                artis = max(6, int(kalan * 0.28))
                mevcut_h = min(hedef_kisim, mevcut_h + artis)
                adim_listesi.append((mevcut_h, 24))
            adim_listesi.append((hedef_kisim, 220))

        def ciz_adim(i=0):
            if not self.baski_animasyonu_aktif:
                return
            if i >= len(adim_listesi):
                self._animasyonu_tamamla(strip_img)
                return

            gosterilen_h, bekleme = adim_listesi[i]
            self.canvas.delete("all")

            self.canvas.create_rectangle(x0, 14, x1, hazne_y + 2, fill="#1E1E22", outline="#3F3F46", width=2)
            self.canvas.create_rectangle(x0 + 18, hazne_y - 8, x1 - 18, hazne_y + 3, fill="#000000", outline="")

            if gosterilen_h > 0:
                alt_parca = kucuk_serit.crop((0, kucuk_serit.height - gosterilen_h, nw, kucuk_serit.height))
                self.tk_img = ImageTk.PhotoImage(alt_parca)
                self.canvas.create_image(cw // 2, hazne_y + 2, anchor="n", image=self.tk_img)

            self.canvas.create_rectangle(x0 + 10, hazne_y - 14, x1 - 10, hazne_y, fill="#27272A", outline="")
            self.canvas.create_text(
                cw // 2, 26, text="BASKI HAZNESİ", fill="#A1A1AA", font=("Segoe UI", 8, "bold")
            )

            self.root.after(bekleme, lambda: ciz_adim(i + 1))

        ciz_adim(0)

    def _animasyonu_tamamla(self, strip_img):
        self.baski_animasyonu_aktif = False
        self._tuvale_goster(strip_img)
        self._galeriye_ekle(strip_img)
        self._retake_butonlarini_guncelle()
        self.durum_lbl.config(text="Çekim tamamlandı! Kaydedebilir veya beğenmediğiniz kareyi yeniden çekebilirsiniz.")

    def _galeriye_ekle(self, img):
        self.galeri.insert(0, (datetime.now().strftime("%H:%M:%S"), img.copy()))
        self.galeri = self.galeri[:6]
        self._galeri_ciz()

    def _galeri_ciz(self):
        for w in self.galeri_liste.winfo_children():
            w.destroy()
        self.galeri_thumbs.clear()

        if not self.galeri:
            self.galeri_bos_lbl.pack(pady=16)
            return
        self.galeri_bos_lbl.pack_forget()

        t = self.temalar[self.aktif_tema]
        for zaman, img in self.galeri:
            kucuk = img.copy()
            kucuk.thumbnail((148, 96), Image.Resampling.LANCZOS)
            th = ImageTk.PhotoImage(kucuk)
            self.galeri_thumbs.append(th)
            b = tk.Button(
                self.galeri_liste,
                image=th,
                text=zaman,
                compound="top",
                font=("Segoe UI", 7),
                bg=t["btn_bg"],
                fg=t["yazi_alt"],
                relief="flat",
                bd=0,
                pady=4,
                cursor="hand2",
                command=lambda im=img: self._galeriden_ac(im),
            )
            b.pack(fill="x", pady=4)

    def _galeriden_ac(self, img):
        self.baski_animasyonu_aktif = False
        self.kamera_aktif = False
        self.son_cikti_img = img
        self._tuvale_goster(img)
        self.durum_lbl.config(text="Galeriden önceki çekim görüntülendi.")

    def _cercevele(self, kareler):
        sablon = self.cerceve_var.get()
        if sablon in ("Klasik Beyaz", "Polaroid"):
            bg_renk, yazi_renk = "#FFFFFF", "#18181B"
        elif sablon == "Özel Renk":
            bg_renk = self.ozel_cerceve_renk
            r, g, b = int(bg_renk[1:3], 16), int(bg_renk[3:5], 16), int(bg_renk[5:7], 16)
            yazi_renk = "#18181B" if (r * 0.299 + g * 0.587 + b * 0.114) > 150 else "#F4F4F5"
        else:
            bg_renk, yazi_renk = "#121215", "#F4F4F5"

        pad = 0 if sablon == "Çerçevesiz" else (36 if sablon == "35mm Negatif" else 28)
        alt_bosluk = 0 if sablon == "Çerçevesiz" else (112 if sablon == "Polaroid" else 74)
        mod = self.mod_var.get()

        secili_oran = self.oran_var.get()
        if secili_oran.startswith("1:1"):
            kw, kh = 540, 540
            kisa_oran = "1:1"
        elif secili_oran.startswith("16:9"):
            kw, kh = 640, 360
            kisa_oran = "16:9"
        else:
            kw, kh = 640, 480
            kisa_oran = "4:3"

        if len(kareler) == 1:
            img = kareler[0]
            tuval = Image.new("RGB", (img.width + pad * 2, img.height + pad + alt_bosluk), bg_renk)
            tuval.paste(img, (pad, pad))
            kare_y_list = [(pad, img.height)]
        elif mod == "2×2 Izgara (Grid)":
            kucukler = [ImageOps.fit(k, (kw, kh), Image.Resampling.LANCZOS) for k in kareler]
            ara = 16
            tuval = Image.new("RGB", (pad * 2 + kw * 2 + ara, pad + kh * 2 + ara + alt_bosluk), bg_renk)
            pozlar = [(pad, pad), (pad + kw + ara, pad), (pad, pad + kh + ara), (pad + kw + ara, pad + kh + ara)]
            for im, pos in zip(kucukler, pozlar):
                tuval.paste(im, pos)
            kare_y_list = [(pad, kh), (pad + kh + ara, kh)]
        else:
            kucukler = [ImageOps.fit(k, (kw, kh), Image.Resampling.LANCZOS) for k in kareler]
            ara = 16
            toplam_h = pad + (len(kucukler) * kh) + ((len(kucukler) - 1) * ara) + alt_bosluk
            tuval = Image.new("RGB", (kw + pad * 2, toplam_h), bg_renk)
            y = pad
            kare_y_list = []
            for im in kucukler:
                tuval.paste(im, (pad, y))
                kare_y_list.append((y, kh))
                y += kh + ara

        draw = ImageDraw.Draw(tuval)
        if sablon in ("Film Şeridi", "35mm Negatif"):
            delik_y = 20
            while delik_y < tuval.height - 20:
                draw.rectangle([8, delik_y, 22, delik_y + 20], fill="#F4F4F5")
                draw.rectangle([tuval.width - 22, delik_y, tuval.width - 8, delik_y + 20], fill="#F4F4F5")
                delik_y += 40

        if sablon == "35mm Negatif":
            try:
                f_kod = ImageFont.truetype("consolab.ttf", 14)
            except Exception:
                f_kod = ImageFont.load_default()
            sari = "#FACC15"
            for idx, (ky, kh_val) in enumerate(kare_y_list):
                kod_y = max(4, ky - 16)
                draw.text((pad + 4, kod_y), f"KODAK 400   ▸ {idx + 1:02d}A", font=f_kod, fill=sari)
                draw.text((tuval.width - pad - 48, kod_y), f"{idx + 1:02d}A", font=f_kod, fill=sari)

        if sablon != "Çerçevesiz":
            parcalar = []
            if self.ozel_not_var.get().strip():
                parcalar.append(self.ozel_not_var.get().strip())
            if self.tarih_var.get():
                parcalar.append(datetime.now().strftime("%d.%m.%Y • %H:%M"))
            alt_yazi = "   |   ".join(parcalar)

            exif_yazi = ""
            if self.exif_var.get():
                exif_yazi = (
                    f"{self.filtre_var.get().upper()}   •   "
                    f"{self.zoom_var.get():.2f}x   •   {kisa_oran}"
                )

            try:
                font = ImageFont.truetype("arial.ttf", 21 if sablon == "Polaroid" else 19)
                f_exif = ImageFont.truetype("consolab.ttf", 13)
            except Exception:
                font = ImageFont.load_default()
                f_exif = ImageFont.load_default()

            base_y = tuval.height - alt_bosluk
            if alt_yazi and exif_yazi:
                bb1 = draw.textbbox((0, 0), alt_yazi, font=font)
                tw1, th1 = bb1[2] - bb1[0], bb1[3] - bb1[1]
                bb2 = draw.textbbox((0, 0), exif_yazi, font=f_exif)
                tw2, th2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
                toplam_yh = th1 + th2 + 8
                y1 = base_y + (alt_bosluk - toplam_yh) // 2
                draw.text(((tuval.width - tw1) // 2, y1), alt_yazi, font=font, fill=yazi_renk)
                draw.text(((tuval.width - tw2) // 2, y1 + th1 + 8), exif_yazi, font=f_exif, fill=yazi_renk)
            elif alt_yazi:
                bb1 = draw.textbbox((0, 0), alt_yazi, font=font)
                tw1, th1 = bb1[2] - bb1[0], bb1[3] - bb1[1]
                draw.text(((tuval.width - tw1) // 2, base_y + (alt_bosluk - th1) // 2), alt_yazi, font=font, fill=yazi_renk)
            elif exif_yazi:
                bb2 = draw.textbbox((0, 0), exif_yazi, font=f_exif)
                tw2, th2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
                draw.text(((tuval.width - tw2) // 2, base_y + (alt_bosluk - th2) // 2), exif_yazi, font=f_exif, fill=yazi_renk)

        return tuval

    def canliya_don(self):
        if self.cap is not None and not self.kamera_aktif:
            self.baski_animasyonu_aktif = False
            self.kamera_aktif = True
            self.son_cikti_img = None
            self.ilerleme_lbl.config(text="")
            self._retake_butonlarini_guncelle()
            self.durum_lbl.config(text="Canlı kamera aktif — Çekim için Space tuşuna basın.")
            self._kare_guncelle()

    def kaydet(self, format_tip="png"):
        if self.son_cikti_img is None:
            messagebox.showinfo("Bilgi", "Kaydetmek için önce bir fotoğraf çekin.")
            return
        ext = ".png" if format_tip == "png" else ".pdf"
        yol = filedialog.asksaveasfilename(
            title=f"Fotoğrafı {format_tip.upper()} Olarak Kaydet",
            initialfile=f"photobooth_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}",
            defaultextension=ext,
            filetypes=[(f"{format_tip.upper()} Dosyası", f"*{ext}")],
        )
        if not yol:
            return
        if format_tip == "png":
            self.son_cikti_img.save(yol)
        else:
            self.son_cikti_img.convert("RGB").save(yol, "PDF", resolution=150.0)
        self.son_kayit_yolu = yol
        self.durum_lbl.config(text=f"Kaydedildi: {os.path.basename(yol)}")
        print(f"{Fore.GREEN}[KAYDEDİLDİ]{Style.RESET_ALL} {yol}")

    def klasorde_goster(self):
        if not self.son_kayit_yolu or not os.path.exists(self.son_kayit_yolu):
            messagebox.showinfo("Bilgi", "Henüz kaydedilmiş bir fotoğraf yok.")
            return
        if os.name == "nt":
            subprocess.run(["explorer", "/select,", os.path.normpath(self.son_kayit_yolu)])
        else:
            subprocess.run(["xdg-open", os.path.dirname(self.son_kayit_yolu)])

    def kapat(self):
        self.kamera_aktif = False
        self.baski_animasyonu_aktif = False
        if self.cap is not None:
            self.cap.release()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FotoKabiniPro(root)
    root.mainloop()
