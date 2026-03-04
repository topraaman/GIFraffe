#!/usr/bin/env python3
"""
GIFraffe - Artistic GIF Creator
A playful, giraffe-themed video to GIF converter
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import subprocess
import os
import threading
import math
import random
import tempfile
from pathlib import Path
from PIL import Image, ImageTk, ImageSequence, ImageDraw, ImageFont, ImageFilter
import numpy as np

class GIFraffeApp:
    # Giraffe-inspired color palette
    COLORS = {
        'bg_dark': '#1a1510',           # Dark chocolate
        'bg_medium': '#2d2418',         # Medium brown
        'bg_light': '#3d3222',          # Light brown
        'giraffe_yellow': '#f5c842',    # Golden yellow
        'giraffe_orange': '#e8973d',    # Warm orange
        'giraffe_amber': '#d4782c',     # Amber
        'spot_brown': '#8b5a2b',        # Spot brown
        'spot_dark': '#5c3d1e',         # Dark spot
        'cream': '#fff8e7',             # Cream white
        'text_light': '#f5e6d3',        # Light text
        'text_muted': '#a89580',        # Muted text
        'success': '#7cb342',           # Green
        'accent_teal': '#4db6ac',       # Teal accent
    }

    def __init__(self, root):
        self.root = root
        self.root.title("GIFraffe")
        self.root.geometry("1000x950")
        self.root.configure(bg=self.COLORS['bg_dark'])

        self.video_path = None
        self.video_duration = 0
        self.gif_frames = []
        self.current_frame = 0
        self.animation_id = None
        self.video_cap = None
        self.timeline_frames = []
        self.spot_canvases = []

        # Configure styles
        self.setup_styles()

        # Create UI
        self.create_widgets()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('default')

        style.configure('Custom.TFrame', background=self.COLORS['bg_dark'])
        style.configure('Card.TFrame', background=self.COLORS['bg_medium'])

        style.configure('Custom.TLabel',
                       background=self.COLORS['bg_dark'],
                       foreground=self.COLORS['text_light'],
                       font=('Helvetica Neue', 11))

    def draw_giraffe_spots(self, canvas, width, height, num_spots=8, opacity_style='light'):
        """Draw decorative giraffe spots on a canvas"""
        canvas.delete("spots")
        random.seed(42)  # Consistent pattern

        colors = {
            'light': self.COLORS['spot_brown'],
            'dark': self.COLORS['spot_dark'],
            'golden': self.COLORS['giraffe_amber']
        }
        spot_color = colors.get(opacity_style, self.COLORS['spot_brown'])

        for i in range(num_spots):
            x = random.randint(10, width - 40)
            y = random.randint(10, height - 40)
            w = random.randint(20, 45)
            h = random.randint(25, 50)

            # Draw irregular blob (overlapping ovals)
            canvas.create_oval(x, y, x+w, y+h, fill=spot_color, outline='', tags="spots")
            canvas.create_oval(x+8, y-5, x+w-5, y+h-8, fill=spot_color, outline='', tags="spots")

    def create_styled_button(self, parent, text, command, style='primary', width=None):
        """Create an artistic styled button"""
        colors = {
            'primary': {
                'bg': self.COLORS['giraffe_yellow'],
                'fg': self.COLORS['bg_dark'],
                'hover': self.COLORS['giraffe_orange']
            },
            'secondary': {
                'bg': self.COLORS['bg_light'],
                'fg': self.COLORS['cream'],
                'hover': self.COLORS['spot_brown']
            },
            'accent': {
                'bg': self.COLORS['giraffe_orange'],
                'fg': self.COLORS['bg_dark'],
                'hover': self.COLORS['giraffe_amber']
            }
        }

        c = colors.get(style, colors['primary'])

        btn = tk.Button(parent,
                       text=text,
                       command=command,
                       font=('Helvetica Neue', 13, 'bold'),
                       bg=c['bg'],
                       fg=c['fg'],
                       activebackground=c['hover'],
                       activeforeground=c['fg'],
                       relief=tk.FLAT,
                       padx=35,
                       pady=14,
                       cursor='hand2',
                       borderwidth=0,
                       highlightthickness=0)

        if width:
            btn.config(width=width)

        # Hover effects
        def on_enter(e):
            btn.config(bg=c['hover'])
        def on_leave(e):
            btn.config(bg=c['bg'])

        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)

        return btn

    def create_widgets(self):
        # Create canvas with scrollbar
        self.canvas = tk.Canvas(self.root, bg=self.COLORS['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)

        self.scrollable_frame = tk.Frame(self.canvas, bg=self.COLORS['bg_dark'])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)
        self.canvas.bind('<Configure>', self._on_canvas_configure)

        # Main container
        main_frame = tk.Frame(self.scrollable_frame, bg=self.COLORS['bg_dark'], padx=40, pady=30)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ═══════════════════════════════════════════
        # HEADER - Artistic GIFraffe branding
        # ═══════════════════════════════════════════
        header_container = tk.Frame(main_frame, bg=self.COLORS['bg_dark'], height=180)
        header_container.pack(fill=tk.X, pady=(0, 30))
        header_container.pack_propagate(False)

        # Decorative header canvas with spots
        header_canvas = tk.Canvas(header_container,
                                 bg=self.COLORS['bg_dark'],
                                 height=180,
                                 highlightthickness=0)
        header_canvas.pack(fill=tk.BOTH, expand=True)

        # Draw decorative spots in header
        self.root.after(100, lambda: self.draw_giraffe_spots(header_canvas, 900, 180, 12, 'dark'))

        # Main title - GIFraffe with playful styling
        title_frame = tk.Frame(header_canvas, bg=self.COLORS['bg_dark'])
        header_canvas.create_window(500, 70, window=title_frame, anchor='center')

        # GIF part in yellow
        title_line = tk.Frame(title_frame, bg=self.COLORS['bg_dark'])
        title_line.pack()

        gif_label = tk.Label(title_line,
                            text="GIF",
                            font=('Helvetica Neue', 52, 'bold'),
                            bg=self.COLORS['bg_dark'],
                            fg=self.COLORS['giraffe_yellow'])
        gif_label.pack(side=tk.LEFT)

        # raffe part in orange
        raffe_label = tk.Label(title_line,
                              text="raffe",
                              font=('Helvetica Neue', 52, 'bold'),
                              bg=self.COLORS['bg_dark'],
                              fg=self.COLORS['giraffe_orange'])
        raffe_label.pack(side=tk.LEFT)

        # Giraffe emoji/icon
        icon_label = tk.Label(title_line,
                             text="  🦒",
                             font=('Apple Color Emoji', 42),
                             bg=self.COLORS['bg_dark'])
        icon_label.pack(side=tk.LEFT)

        # Tagline
        tagline = tk.Label(title_frame,
                          text="~ Turn your videos into beautiful loops ~",
                          font=('Georgia', 14, 'italic'),
                          bg=self.COLORS['bg_dark'],
                          fg=self.COLORS['text_muted'])
        tagline.pack(pady=(8, 0))

        # ═══════════════════════════════════════════
        # IMPORT SECTION - Artistic card design
        # ═══════════════════════════════════════════
        import_card = tk.Frame(main_frame, bg=self.COLORS['bg_medium'])
        import_card.pack(fill=tk.X, pady=(0, 25))

        # Top accent bar
        accent_bar = tk.Frame(import_card, bg=self.COLORS['giraffe_yellow'], height=4)
        accent_bar.pack(fill=tk.X)

        import_inner = tk.Frame(import_card, bg=self.COLORS['bg_medium'], padx=30, pady=25)
        import_inner.pack(fill=tk.X)

        # Section header with icon
        header_row = tk.Frame(import_inner, bg=self.COLORS['bg_medium'])
        header_row.pack(fill=tk.X, pady=(0, 15))

        tk.Label(header_row,
                text="📂",
                font=('Apple Color Emoji', 18),
                bg=self.COLORS['bg_medium']).pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(header_row,
                text="Import Your Video",
                font=('Helvetica Neue', 16, 'bold'),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['cream']).pack(side=tk.LEFT)

        # Import button
        self.browse_btn = self.create_styled_button(
            import_inner,
            "🎬  Choose Video File",
            self.browse_file,
            style='primary'
        )
        self.browse_btn.pack(anchor='w')

        # Supported formats hint
        formats_frame = tk.Frame(import_inner, bg=self.COLORS['bg_medium'])
        formats_frame.pack(anchor='w', pady=(12, 0))

        tk.Label(formats_frame,
                text="Supports: ",
                font=('Helvetica Neue', 10),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['text_muted']).pack(side=tk.LEFT)

        for fmt in ['MP4', 'MOV', 'AVI', 'MKV', 'WebM']:
            tk.Label(formats_frame,
                    text=fmt,
                    font=('Helvetica Neue', 9, 'bold'),
                    bg=self.COLORS['spot_brown'],
                    fg=self.COLORS['cream'],
                    padx=8,
                    pady=2).pack(side=tk.LEFT, padx=2)

        # ═══════════════════════════════════════════
        # EDITOR SECTION (hidden initially)
        # ═══════════════════════════════════════════
        self.editor_frame = tk.Frame(main_frame, bg=self.COLORS['bg_dark'])

        # Video Info Banner
        info_card = tk.Frame(self.editor_frame, bg=self.COLORS['bg_light'])
        info_card.pack(fill=tk.X, pady=(0, 20))

        info_inner = tk.Frame(info_card, bg=self.COLORS['bg_light'], padx=20, pady=15)
        info_inner.pack(fill=tk.X)

        tk.Label(info_inner,
                text="🎥",
                font=('Apple Color Emoji', 16),
                bg=self.COLORS['bg_light']).pack(side=tk.LEFT, padx=(0, 10))

        self.info_label = tk.Label(info_inner,
                                  text="",
                                  font=('Helvetica Neue', 11),
                                  bg=self.COLORS['bg_light'],
                                  fg=self.COLORS['cream'])
        self.info_label.pack(side=tk.LEFT)

        # ═══════════════════════════════════════════
        # TIMELINE SECTION - The creative workspace
        # ═══════════════════════════════════════════
        timeline_card = tk.Frame(self.editor_frame, bg=self.COLORS['bg_medium'])
        timeline_card.pack(fill=tk.X, pady=(0, 25))

        # Timeline accent bar
        tk.Frame(timeline_card, bg=self.COLORS['giraffe_orange'], height=4).pack(fill=tk.X)

        # Timeline header
        timeline_header = tk.Frame(timeline_card, bg=self.COLORS['bg_light'])
        timeline_header.pack(fill=tk.X)

        th_inner = tk.Frame(timeline_header, bg=self.COLORS['bg_light'], padx=20, pady=12)
        th_inner.pack(fill=tk.X)

        tk.Label(th_inner,
                text="✂️",
                font=('Apple Color Emoji', 16),
                bg=self.COLORS['bg_light']).pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(th_inner,
                text="Timeline",
                font=('Helvetica Neue', 14, 'bold'),
                bg=self.COLORS['bg_light'],
                fg=self.COLORS['giraffe_yellow']).pack(side=tk.LEFT)

        self.timeline_duration_label = tk.Label(th_inner,
                                               text="",
                                               font=('Helvetica Neue', 11, 'bold'),
                                               bg=self.COLORS['bg_light'],
                                               fg=self.COLORS['giraffe_orange'])
        self.timeline_duration_label.pack(side=tk.RIGHT)

        # Timeline content
        timeline_content = tk.Frame(timeline_card, bg=self.COLORS['bg_medium'], padx=20, pady=20)
        timeline_content.pack(fill=tk.X)

        # Video frame strip
        self.timeline_canvas = tk.Canvas(timeline_content,
                                        height=120,
                                        bg=self.COLORS['bg_dark'],
                                        highlightthickness=2,
                                        highlightbackground=self.COLORS['spot_brown'])
        self.timeline_canvas.pack(fill=tk.X, pady=(0, 20))

        # Timeline sliders with artistic styling
        sliders_frame = tk.Frame(timeline_content, bg=self.COLORS['bg_medium'])
        sliders_frame.pack(fill=tk.X)

        # Start time slider
        start_row = tk.Frame(sliders_frame, bg=self.COLORS['bg_medium'])
        start_row.pack(fill=tk.X, pady=(0, 12))

        self.start_time_label = tk.Label(start_row,
                                         text="▶ Start: 0.00s",
                                         font=('Helvetica Neue', 11, 'bold'),
                                         bg=self.COLORS['bg_medium'],
                                         fg=self.COLORS['success'],
                                         width=14,
                                         anchor='w')
        self.start_time_label.pack(side=tk.LEFT, padx=(0, 15))

        self.start_slider = tk.Scale(start_row,
                                    from_=0, to=10,
                                    resolution=0.01,
                                    orient=tk.HORIZONTAL,
                                    command=self.on_timeline_change,
                                    bg=self.COLORS['bg_medium'],
                                    fg=self.COLORS['success'],
                                    highlightthickness=0,
                                    troughcolor=self.COLORS['bg_dark'],
                                    activebackground=self.COLORS['success'],
                                    showvalue=False,
                                    sliderlength=30,
                                    width=16)
        self.start_slider.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # End time slider
        end_row = tk.Frame(sliders_frame, bg=self.COLORS['bg_medium'])
        end_row.pack(fill=tk.X)

        self.end_time_label = tk.Label(end_row,
                                       text="◼ End: 3.00s",
                                       font=('Helvetica Neue', 11, 'bold'),
                                       bg=self.COLORS['bg_medium'],
                                       fg=self.COLORS['giraffe_orange'],
                                       width=14,
                                       anchor='w')
        self.end_time_label.pack(side=tk.LEFT, padx=(0, 15))

        self.end_slider = tk.Scale(end_row,
                                  from_=0, to=10,
                                  resolution=0.01,
                                  orient=tk.HORIZONTAL,
                                  command=self.on_timeline_change,
                                  bg=self.COLORS['bg_medium'],
                                  fg=self.COLORS['giraffe_orange'],
                                  highlightthickness=0,
                                  troughcolor=self.COLORS['bg_dark'],
                                  activebackground=self.COLORS['giraffe_orange'],
                                  showvalue=False,
                                  sliderlength=30,
                                  width=16)
        self.end_slider.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.end_slider.set(3.0)

        # ═══════════════════════════════════════════
        # SETTINGS PANEL - Two column layout
        # ═══════════════════════════════════════════
        settings_row = tk.Frame(self.editor_frame, bg=self.COLORS['bg_dark'])
        settings_row.pack(fill=tk.X, pady=(0, 25))

        # Left column - Output settings
        left_card = tk.Frame(settings_row, bg=self.COLORS['bg_medium'])
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        tk.Frame(left_card, bg=self.COLORS['accent_teal'], height=4).pack(fill=tk.X)

        left_inner = tk.Frame(left_card, bg=self.COLORS['bg_medium'], padx=20, pady=20)
        left_inner.pack(fill=tk.X)

        # Output header
        out_header = tk.Frame(left_inner, bg=self.COLORS['bg_medium'])
        out_header.pack(fill=tk.X, pady=(0, 15))

        tk.Label(out_header,
                text="⚙️",
                font=('Apple Color Emoji', 14),
                bg=self.COLORS['bg_medium']).pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(out_header,
                text="Output Settings",
                font=('Helvetica Neue', 12, 'bold'),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['accent_teal']).pack(side=tk.LEFT)

        # Width selector
        tk.Label(left_inner,
                text="WIDTH",
                font=('Helvetica Neue', 9, 'bold'),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['text_muted']).pack(anchor='w', pady=(0, 5))

        self.gif_width = tk.StringVar(value="540")
        width_combo = ttk.Combobox(left_inner,
                                   textvariable=self.gif_width,
                                   values=["177 (Tumblr small)", "268 (Tumblr med)", "540 (Standard)", "720 (HD)"],
                                   state='readonly',
                                   font=('Helvetica Neue', 10),
                                   width=20)
        width_combo.pack(anchor='w', pady=(0, 15))
        width_combo.current(2)

        # FPS selector
        tk.Label(left_inner,
                text="FRAME RATE",
                font=('Helvetica Neue', 9, 'bold'),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['text_muted']).pack(anchor='w', pady=(0, 5))

        self.fps = tk.StringVar(value="30")
        fps_combo = ttk.Combobox(left_inner,
                                textvariable=self.fps,
                                values=["15 FPS (Smaller file)", "24 FPS (Cinematic)", "30 FPS (Smooth)", "60 FPS (Ultra smooth)"],
                                state='readonly',
                                font=('Helvetica Neue', 10),
                                width=20)
        fps_combo.pack(anchor='w')
        fps_combo.current(2)

        # Right column - Effects
        right_card = tk.Frame(settings_row, bg=self.COLORS['bg_medium'])
        right_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        tk.Frame(right_card, bg=self.COLORS['giraffe_amber'], height=4).pack(fill=tk.X)

        right_inner = tk.Frame(right_card, bg=self.COLORS['bg_medium'], padx=20, pady=20)
        right_inner.pack(fill=tk.X)

        # Effects header
        fx_header = tk.Frame(right_inner, bg=self.COLORS['bg_medium'])
        fx_header.pack(fill=tk.X, pady=(0, 15))

        tk.Label(fx_header,
                text="✨",
                font=('Apple Color Emoji', 14),
                bg=self.COLORS['bg_medium']).pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(fx_header,
                text="Enhancement",
                font=('Helvetica Neue', 12, 'bold'),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['giraffe_amber']).pack(side=tk.LEFT)

        # Sharpen control
        sharpen_row = tk.Frame(right_inner, bg=self.COLORS['bg_medium'])
        sharpen_row.pack(fill=tk.X, pady=(0, 12))

        self.sharpen_label = tk.Label(sharpen_row,
                                      text="Sharpen: 0.3",
                                      font=('Helvetica Neue', 10, 'bold'),
                                      bg=self.COLORS['bg_medium'],
                                      fg=self.COLORS['cream'],
                                      width=12,
                                      anchor='w')
        self.sharpen_label.pack(side=tk.LEFT)

        self.sharpen_var = tk.DoubleVar(value=0.3)
        sharpen_slider = tk.Scale(sharpen_row,
                                 from_=0, to=1.0,
                                 resolution=0.05,
                                 orient=tk.HORIZONTAL,
                                 variable=self.sharpen_var,
                                 command=self.update_sharpen_label,
                                 bg=self.COLORS['bg_medium'],
                                 fg=self.COLORS['giraffe_yellow'],
                                 highlightthickness=0,
                                 troughcolor=self.COLORS['bg_dark'],
                                 activebackground=self.COLORS['giraffe_yellow'],
                                 showvalue=False,
                                 sliderlength=25,
                                 width=14)
        sharpen_slider.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Denoise control
        denoise_row = tk.Frame(right_inner, bg=self.COLORS['bg_medium'])
        denoise_row.pack(fill=tk.X)

        self.denoise_label = tk.Label(denoise_row,
                                      text="Denoise: 0.5",
                                      font=('Helvetica Neue', 10, 'bold'),
                                      bg=self.COLORS['bg_medium'],
                                      fg=self.COLORS['cream'],
                                      width=12,
                                      anchor='w')
        self.denoise_label.pack(side=tk.LEFT)

        self.denoise_var = tk.DoubleVar(value=0.5)
        denoise_slider = tk.Scale(denoise_row,
                                 from_=0, to=1.5,
                                 resolution=0.05,
                                 orient=tk.HORIZONTAL,
                                 variable=self.denoise_var,
                                 command=self.update_denoise_label,
                                 bg=self.COLORS['bg_medium'],
                                 fg=self.COLORS['giraffe_yellow'],
                                 highlightthickness=0,
                                 troughcolor=self.COLORS['bg_dark'],
                                 activebackground=self.COLORS['giraffe_yellow'],
                                 showvalue=False,
                                 sliderlength=25,
                                 width=14)
        denoise_slider.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # ═══════════════════════════════════════════
        # RENDER BUTTON - Big and beautiful
        # ═══════════════════════════════════════════
        render_section = tk.Frame(self.editor_frame, bg=self.COLORS['bg_dark'])
        render_section.pack(fill=tk.X, pady=(10, 0))

        self.create_btn = self.create_styled_button(
            render_section,
            "🦒  Create GIF",
            self.create_gif,
            style='primary'
        )
        self.create_btn.config(font=('Helvetica Neue', 16, 'bold'), padx=60, pady=18)
        self.create_btn.pack()

        # ═══════════════════════════════════════════
        # PROGRESS SECTION
        # ═══════════════════════════════════════════
        self.progress_frame = tk.Frame(main_frame, bg=self.COLORS['bg_medium'])

        tk.Frame(self.progress_frame, bg=self.COLORS['giraffe_yellow'], height=4).pack(fill=tk.X)

        progress_inner = tk.Frame(self.progress_frame, bg=self.COLORS['bg_medium'], padx=30, pady=30)
        progress_inner.pack(fill=tk.X)

        self.progress_label = tk.Label(progress_inner,
                                      text="",
                                      font=('Helvetica Neue', 12, 'bold'),
                                      bg=self.COLORS['bg_medium'],
                                      fg=self.COLORS['giraffe_yellow'])
        self.progress_label.pack(pady=(0, 15))

        # Custom progress bar frame
        progress_bg = tk.Frame(progress_inner, bg=self.COLORS['bg_dark'], height=24)
        progress_bg.pack(fill=tk.X, padx=20)
        progress_bg.pack_propagate(False)

        self.progress_fill = tk.Frame(progress_bg, bg=self.COLORS['giraffe_orange'], width=0)
        self.progress_fill.place(x=0, y=0, relheight=1)

        self.progress_bar_width = 0

        # ═══════════════════════════════════════════
        # PREVIEW SECTION
        # ═══════════════════════════════════════════
        self.preview_frame = tk.Frame(main_frame, bg=self.COLORS['bg_medium'])

        tk.Frame(self.preview_frame, bg=self.COLORS['success'], height=4).pack(fill=tk.X)

        preview_inner = tk.Frame(self.preview_frame, bg=self.COLORS['bg_medium'], padx=30, pady=25)
        preview_inner.pack(fill=tk.X)

        # Success header
        success_row = tk.Frame(preview_inner, bg=self.COLORS['bg_medium'])
        success_row.pack(pady=(0, 20))

        tk.Label(success_row,
                text="🎉",
                font=('Apple Color Emoji', 24),
                bg=self.COLORS['bg_medium']).pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(success_row,
                text="Your GIF is ready!",
                font=('Helvetica Neue', 18, 'bold'),
                bg=self.COLORS['bg_medium'],
                fg=self.COLORS['success']).pack(side=tk.LEFT)

        # Preview container with decorative border
        preview_container = tk.Frame(preview_inner, bg=self.COLORS['giraffe_yellow'], padx=3, pady=3)
        preview_container.pack(pady=(0, 15))

        self.preview_label = tk.Label(preview_container, bg=self.COLORS['bg_dark'])
        self.preview_label.pack()

        self.preview_info = tk.Label(preview_inner,
                                    text="",
                                    font=('Helvetica Neue', 11),
                                    bg=self.COLORS['bg_medium'],
                                    fg=self.COLORS['text_muted'])
        self.preview_info.pack(pady=(0, 20))

        # Action buttons
        button_row = tk.Frame(preview_inner, bg=self.COLORS['bg_medium'])
        button_row.pack()

        self.download_btn = self.create_styled_button(
            button_row,
            "💾  Save GIF",
            self.download_gif,
            style='primary'
        )
        self.download_btn.pack(side=tk.LEFT, padx=8)

        self.new_btn = self.create_styled_button(
            button_row,
            "🔄  Make Another",
            self.reset_app,
            style='secondary'
        )
        self.new_btn.pack(side=tk.LEFT, padx=8)

        # ═══════════════════════════════════════════
        # STATUS FOOTER
        # ═══════════════════════════════════════════
        self.status_label = tk.Label(main_frame,
                                    text="",
                                    font=('Helvetica Neue', 10),
                                    bg=self.COLORS['bg_dark'],
                                    fg=self.COLORS['success'])
        self.status_label.pack(pady=20)

        # Spacer
        tk.Frame(main_frame, bg=self.COLORS['bg_dark'], height=40).pack()

    def _on_mousewheel(self, event):
        if event.num == 4 or event.delta > 0:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5 or event.delta < 0:
            self.canvas.yview_scroll(1, "units")

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_frame, width=event.width)

    def update_sharpen_label(self, value):
        self.sharpen_label.config(text=f"Sharpen: {float(value):.1f}")

    def update_denoise_label(self, value):
        self.denoise_label.config(text=f"Denoise: {float(value):.1f}")

    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Choose a Video",
            filetypes=[
                ("Video files", "*.mp4 *.mov *.avi *.mkv *.webm"),
                ("All files", "*.*")
            ]
        )

        if filename:
            self.load_video(filename)

    def load_video(self, path):
        self.video_path = path

        try:
            self.video_cap = cv2.VideoCapture(path)

            if not self.video_cap.isOpened():
                raise Exception("Could not open video file")

            width = int(self.video_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.video_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.video_cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(self.video_cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.video_duration = frame_count / fps if fps > 0 else 0

            filename = os.path.basename(path)
            self.info_label.config(
                text=f"{filename}  •  {width}×{height}  •  {fps:.0f}fps  •  {self.video_duration:.1f}s"
            )

            self.start_slider.config(to=self.video_duration)
            self.end_slider.config(to=self.video_duration)
            self.end_slider.set(min(3.0, self.video_duration))

            self.extract_timeline_frames()

            self.editor_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

            self.status_label.config(text="✓ Video loaded! Select your clip range below.",
                                   fg=self.COLORS['success'])

            self.root.update_idletasks()
            self.canvas.yview_moveto(0.15)

        except Exception as e:
            messagebox.showerror("Oops!", f"Couldn't load that video:\n{str(e)}")

    def extract_timeline_frames(self):
        self.timeline_frames = []
        num_frames = 10

        for i in range(num_frames):
            frame_time = (i / (num_frames - 1)) * self.video_duration
            self.video_cap.set(cv2.CAP_PROP_POS_MSEC, frame_time * 1000)
            ret, frame = self.video_cap.read()

            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(frame_rgb)

                aspect = pil_image.width / pil_image.height
                new_height = 110
                new_width = int(new_height * aspect)
                pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                self.timeline_frames.append(ImageTk.PhotoImage(pil_image))

        self.draw_timeline()

    def draw_timeline(self):
        self.timeline_canvas.delete("all")

        if not self.timeline_frames:
            return

        canvas_width = self.timeline_canvas.winfo_width()
        if canvas_width <= 1:
            canvas_width = 900

        x_offset = 0
        frame_width = canvas_width // len(self.timeline_frames)

        for idx, frame_img in enumerate(self.timeline_frames):
            self.timeline_canvas.create_image(x_offset, 5,
                                             image=frame_img,
                                             anchor='nw')
            x_offset += frame_width

        start = self.start_slider.get()
        end = self.end_slider.get()

        start_x = (start / self.video_duration) * canvas_width
        end_x = (end / self.video_duration) * canvas_width

        # Dark overlay on unselected
        self.timeline_canvas.create_rectangle(0, 0, start_x, 120,
                                             fill='#000000',
                                             stipple='gray75',
                                             outline='')

        self.timeline_canvas.create_rectangle(end_x, 0, canvas_width, 120,
                                             fill='#000000',
                                             stipple='gray75',
                                             outline='')

        # Selection markers
        self.timeline_canvas.create_line(start_x, 0, start_x, 120,
                                        fill=self.COLORS['success'], width=3)
        self.timeline_canvas.create_line(end_x, 0, end_x, 120,
                                        fill=self.COLORS['giraffe_orange'], width=3)

        # Selection box
        self.timeline_canvas.create_rectangle(start_x, 0, end_x, 120,
                                             outline=self.COLORS['giraffe_yellow'],
                                             width=2)

    def on_timeline_change(self, value=None):
        start = self.start_slider.get()
        end = self.end_slider.get()

        if end <= start:
            end = min(start + 0.1, self.video_duration)
            self.end_slider.set(end)

        duration = end - start

        self.start_time_label.config(text=f"▶ Start: {start:.2f}s")
        self.end_time_label.config(text=f"◼ End: {end:.2f}s")
        self.timeline_duration_label.config(text=f"Selected: {duration:.2f}s")

        self.draw_timeline()

    def update_progress(self, value, text):
        self.progress_label.config(text=text)
        # Animate progress bar
        target_width = int((value / 100) * 400)
        self.progress_fill.place(width=target_width)

    def create_gif(self):
        if not self.video_path:
            messagebox.showwarning("Hold on!", "Please import a video first 🦒")
            return

        try:
            start = self.start_slider.get()
            end = self.end_slider.get()
            duration = end - start

            if duration <= 0:
                messagebox.showerror("Oops!",
                                   "End time needs to be after start time")
                return

            width_text = self.gif_width.get()
            width = int(width_text.split()[0])
            fps_text = self.fps.get()
            fps = int(fps_text.split()[0])
            sharpen = self.sharpen_var.get()
            denoise = self.denoise_var.get()

            self.create_btn.config(state='disabled')
            self.browse_btn.config(state='disabled')

            self.preview_frame.pack_forget()

            self.progress_frame.pack(fill=tk.X, pady=25)
            self.update_progress(0, "Starting up...")

            thread = threading.Thread(
                target=self._create_gif_thread,
                args=(start, duration, width, fps, sharpen, denoise)
            )
            thread.daemon = True
            thread.start()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _create_gif_thread(self, start_time, duration, width, fps, sharpen, denoise):
        try:
            tmp_fd, self.temp_gif_path = tempfile.mkstemp(suffix='.gif', prefix='gifraffe_')
            os.close(tmp_fd)

            self.root.after(0, lambda: self.update_progress(15, "🔍 Analyzing video..."))

            probe_cmd = [
                'ffprobe', '-v', 'error',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height',
                '-of', 'csv=s=x:p=0',
                self.video_path
            ]

            result = subprocess.run(probe_cmd, capture_output=True, text=True)
            orig_width, orig_height = map(int, result.stdout.strip().split('x'))
            height = int(orig_height * (width / orig_width))

            filters = [
                f'scale={width}:{height}:flags=lanczos',
                f'fps={fps}'
            ]

            if sharpen > 0:
                filters.append(f'unsharp=5:5:{sharpen}')
            if denoise > 0:
                filters.append(f'hqdn3d={denoise}')

            vf = ','.join(filters)

            self.root.after(0, lambda: self.update_progress(35, "🎨 Creating color palette..."))

            palette_fd, palette_path = tempfile.mkstemp(suffix='.png', prefix='gifraffe_palette_')
            os.close(palette_fd)

            palette_cmd = [
                'ffmpeg', '-y',
                '-ss', str(start_time),
                '-t', str(duration),
                '-i', self.video_path,
                '-vf', f'{vf},palettegen=max_colors=256:stats_mode=diff',
                palette_path
            ]

            subprocess.run(palette_cmd, check=True, capture_output=True)

            self.root.after(0, lambda: self.update_progress(60, "🦒 Rendering frames..."))

            gif_cmd = [
                'ffmpeg', '-y',
                '-ss', str(start_time),
                '-t', str(duration),
                '-i', self.video_path,
                '-i', palette_path,
                '-filter_complex',
                f'[0:v]{vf}[v];[v][1:v]paletteuse=dither=bayer:bayer_scale=5',
                '-loop', '0',
                self.temp_gif_path
            ]

            subprocess.run(gif_cmd, check=True, capture_output=True)

            if os.path.exists(palette_path):
                os.remove(palette_path)

            file_size = os.path.getsize(self.temp_gif_path)
            size_mb = file_size / (1024 * 1024)

            self.root.after(0, lambda: self.update_progress(100, "✨ Done!"))

            self.root.after(500, lambda: self.show_preview(width, height, fps, duration, size_mb))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Render Error", str(e)))
            self.root.after(0, self._creation_complete)

    def show_preview(self, width, height, fps, duration, size_mb):
        try:
            gif = Image.open(self.temp_gif_path)
            self.gif_frames = []

            for frame in ImageSequence.Iterator(gif):
                frame = frame.convert('RGBA')
                self.gif_frames.append(ImageTk.PhotoImage(frame))

            if self.gif_frames:
                self.preview_label.config(image=self.gif_frames[0])
                self.current_frame = 0
                self.animate_gif()

            info_text = f"{size_mb:.2f} MB  •  {width}×{height}  •  {fps}fps  •  {duration:.2f}s"
            if size_mb > 8:
                info_text += "\n⚠️ Over 8MB - might be too big for Tumblr"
            self.preview_info.config(text=info_text)

            self.progress_frame.pack_forget()
            self.preview_frame.pack(fill=tk.X, pady=25)

            self.status_label.config(text="", fg=self.COLORS['success'])

            self.create_btn.config(state='normal')
            self.browse_btn.config(state='normal')

            self.root.update_idletasks()
            self.canvas.yview_moveto(1.0)

        except Exception as e:
            messagebox.showerror("Preview Error", str(e))
            self._creation_complete()

    def animate_gif(self):
        if not self.gif_frames:
            return
        self.current_frame = (self.current_frame + 1) % len(self.gif_frames)
        self.preview_label.config(image=self.gif_frames[self.current_frame])
        self.animation_id = self.root.after(50, self.animate_gif)

    def download_gif(self):
        if not hasattr(self, 'temp_gif_path') or not os.path.exists(self.temp_gif_path):
            messagebox.showerror("Oops!", "No GIF to save yet")
            return

        output_path = filedialog.asksaveasfilename(
            defaultextension=".gif",
            filetypes=[("GIF files", "*.gif")],
            initialfile=f"gifraffe_{int(self.start_slider.get())}s.gif"
        )

        if output_path:
            try:
                import shutil
                shutil.copy2(self.temp_gif_path, output_path)

                messagebox.showinfo("Saved! 🦒",
                                  f"Your GIF is saved at:\n{output_path}")

                if messagebox.askyesno("Open Location", "Show in Finder?"):
                    subprocess.run(['open', '-R', output_path])

            except Exception as e:
                messagebox.showerror("Save Error", str(e))

    def reset_app(self):
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None

        self.gif_frames = []
        self.timeline_frames = []

        if self.video_cap:
            self.video_cap.release()
            self.video_cap = None

        self.preview_frame.pack_forget()
        self.editor_frame.pack_forget()

        self.video_path = None
        self.video_duration = 0

        self.status_label.config(text="")

        self.create_btn.config(state='normal')
        self.browse_btn.config(state='normal')

        self.canvas.yview_moveto(0)

    def _creation_complete(self):
        self.create_btn.config(state='normal')
        self.browse_btn.config(state='normal')
        self.progress_frame.pack_forget()

def main():
    try:
        subprocess.run(['ffmpeg', '-version'],
                      capture_output=True,
                      check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "FFmpeg Required",
            "FFmpeg is not installed.\n\nInstall via: brew install ffmpeg"
        )
        return

    root = tk.Tk()
    app = GIFraffeApp(root)

    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')

    root.mainloop()

if __name__ == "__main__":
    main()
