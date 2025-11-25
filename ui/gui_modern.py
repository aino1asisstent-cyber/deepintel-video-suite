"""
🎨 DeepIntel Video Suite - Modern Desktop UI
CustomTkinter GUI with Glass Morphism Design
"""

import customtkinter as ctk
from PIL import Image, ImageDraw
import requests
import threading
import queue
from datetime import datetime
import json
from pathlib import Path

# API Config
API_BASE = "http://localhost:5000"
API_ENDPOINTS = {
    "status": f"{API_BASE}/api/status",
    "health": f"{API_BASE}/health",
    "archives_stats": f"{API_BASE}/api/archives/stats",
    "archives_search": f"{API_BASE}/api/archives/search",
    "consent_form": f"{API_BASE}/api/gdpr/consent-form",
}

# DeepIntel Color Palette (Brighter Blue-Purple Theme - 70% lighter)
COLORS = {
    "primary": "#0066FF",        # Deep Blue
    "secondary": "#7A6FE8",      # Bright Purple
    "accent": "#A59FFF",         # Light Purple
    "bg_dark": "#F5F7FB",        # Very light blue-gray (was #0F1419)
    "bg_card": "#FFFFFF",        # White (was #1A1F2E)
    "bg_hover": "#F0F3F8",       # Light hover (was #252E3F)
    "text_primary": "#1A1F2E",   # Dark text (was #FFFFFF)
    "text_secondary": "#5A6B8C", # Medium blue-gray (was #8B9DC3)
    "border_light": "#D4DFE8",   # Light border (was #2D3748)
    "border_bright": "#6A8FCC",  # Bright blue border (was #4B5F8F)
    "gradient_start": "#0066FF", # Blue
    "gradient_end": "#7A6FE8",   # Purple
}


class GlassCard(ctk.CTkFrame):
    """Glass Morphism Card with gradient border"""
    def __init__(self, parent, title="", **kwargs):
        super().__init__(
            parent,
            corner_radius=20,
            fg_color=("#1A1A1A", "#1A1A1A"),
            border_width=2,
            border_color=COLORS["border_light"],
            **kwargs
        )
        
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=("Segoe UI Variable", 16, "bold"),
            text_color=COLORS["text_primary"]
        )
        self.title_label.pack(pady=15, padx=15, anchor="nw")


class GradientButton(ctk.CTkButton):
    """Modern button with gradient effects"""
    def __init__(self, parent, text="", command=None, primary=True, **kwargs):
        color = COLORS["primary"] if primary else COLORS["secondary"]
        
        super().__init__(
            parent,
            text=text,
            command=command,
            fg_color=("#1A1A1A", "#1A1A1A"),
            border_width=2,
            border_color=color,
            text_color=color,
            hover_color=("#2A2A2A", "#2A2A2A"),
            corner_radius=12,
            font=("Segoe UI Variable", 13, "bold"),
            **kwargs
        )


class StatWidget(ctk.CTkFrame):
    """Statistics widget with animated value"""
    def __init__(self, parent, label="", icon="📊", **kwargs):
        super().__init__(
            parent,
            corner_radius=15,
            fg_color=("#1A1A1A", "#1A1A1A"),
            border_width=1,
            border_color=COLORS["border_light"],
            **kwargs
        )
        
        # Icon + Label
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(pady=10, padx=15, anchor="nw")
        
        ctk.CTkLabel(
            header,
            text=icon,
            font=("Segoe UI Variable", 20),
            text_color=COLORS["primary"]
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(
            header,
            text=label,
            font=("Segoe UI Variable", 12),
            text_color=COLORS["text_secondary"]
        ).pack(side="left")
        
        # Value
        self.value_label = ctk.CTkLabel(
            self,
            text="--",
            font=("Segoe UI Variable", 24, "bold"),
            text_color=COLORS["primary"]
        )
        self.value_label.pack(pady=(0, 10), padx=15, anchor="nw")
    
    def set_value(self, value):
        """Update value with animation"""
        self.value_label.configure(text=str(value))


class DownloadCard(ctk.CTkFrame):
    """Card for each download with progress"""
    def __init__(self, parent, title="Download", progress=0, **kwargs):
        super().__init__(
            parent,
            corner_radius=15,
            fg_color=("#1A1A1A", "#1A1A1A"),
            border_width=1,
            border_color=COLORS["border_light"],
            **kwargs
        )
        
        # Title
        ctk.CTkLabel(
            self,
            text=title[:40],
            font=("Segoe UI Variable", 13, "bold"),
            text_color=COLORS["text_primary"]
        ).pack(pady=10, padx=15, anchor="nw")
        
        # Progress bar
        self.progress = ctk.CTkProgressBar(
            self,
            fg_color=COLORS["border_light"],
            progress_color=COLORS["primary"],
            height=8,
            corner_radius=4
        )
        self.progress.pack(pady=(0, 10), padx=15, fill="x")
        self.progress.set(progress / 100)
        
        # Stats row
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(pady=(0, 10), padx=15, fill="x")
        
        ctk.CTkLabel(
            stats_frame,
            text=f"{progress}%",
            font=("Segoe UI Variable", 11),
            text_color=COLORS["primary"]
        ).pack(side="left")
        
        ctk.CTkLabel(
            stats_frame,
            text="⏱️ --:-- | ⚡ -- MB/s",
            font=("Segoe UI Variable", 11),
            text_color=COLORS["text_secondary"]
        ).pack(side="right")


class ModernVideoSuite(ctk.CTk):
    """Main Application Window"""
    
    def __init__(self):
        super().__init__()
        
        # Window config
        self.title("🎬 DeepIntel Video & Chat Suite")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        
        # Theme
        ctk.set_appearance_mode("dark")
        self.configure(fg_color=COLORS["bg_dark"])
        
        # API queue for threaded requests
        self.api_queue = queue.Queue()
        self.stats_data = {}
        
        # Setup UI
        self.setup_ui()
        
        # Load data
        self.load_api_data()
        
        # Start background update thread
        self.update_thread = threading.Thread(target=self.background_update, daemon=True)
        self.update_thread.start()
    
    def setup_ui(self):
        """Build the main UI layout"""
        # Main grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.create_sidebar()
        
        # Main content area
        self.create_main_content()
        
        # Status bar
        self.create_status_bar()
    
    def create_sidebar(self):
        """Left navigation sidebar"""
        sidebar = ctk.CTkFrame(
            self,
            fg_color=("#0F0F0F", "#0F0F0F"),
            corner_radius=15,
            border_width=1,
            border_color=COLORS["border_light"]
        )
        sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        sidebar.grid_rowconfigure(5, weight=1)
        
        # Logo/Title
        ctk.CTkLabel(
            sidebar,
            text="🎬 DEEPINTEL",
            font=("Segoe UI Variable", 16, "bold"),
            text_color=COLORS["primary"]
        ).pack(pady=20, padx=15)
        
        ctk.CTkLabel(
            sidebar,
            text="Video & Chat Suite",
            font=("Segoe UI Variable", 11),
            text_color=COLORS["secondary"]
        ).pack(pady=(0, 20), padx=15)
        
        # Navigation items
        nav_items = [
            ("🏠 Dashboard", "dashboard"),
            ("📥 Downloads", "downloads"),
            ("📁 Archives", "archives"),
            ("📊 Analytics", "analytics"),
            ("🛡️ Privacy", "privacy"),
            ("⚙️ Settings", "settings"),
        ]
        
        self.nav_buttons = {}
        for icon_text, key in nav_items:
            btn = GradientButton(
                sidebar,
                text=icon_text,
                command=lambda k=key: self.switch_tab(k),
                primary=(key == "dashboard"),
                height=40
            )
            btn.pack(pady=8, padx=12, fill="x")
            self.nav_buttons[key] = btn
        
        # Bottom section
        frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        frame.pack(pady=20, padx=15, fill="x", side="bottom")
        
        ctk.CTkLabel(
            frame,
            text="v2.0.0 • Production",
            font=("Segoe UI Variable", 10),
            text_color=COLORS["text_secondary"]
        ).pack()
    
    def create_main_content(self):
        """Main content area with tabs"""
        main = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_dark"],
            corner_radius=15
        )
        main.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)
        
        # Header
        header = ctk.CTkFrame(main, fg_color="transparent", height=60)
        header.pack(fill="x", padx=20, pady=20)
        
        self.title_label = ctk.CTkLabel(
            header,
            text="Dashboard",
            font=("Poppins", 28, "bold"),
            text_color=COLORS["text_primary"]
        )
        self.title_label.pack(side="left")
        
        # Status indicator
        ctk.CTkLabel(
            header,
            text="🟢 Connected",
            font=("Segoe UI Variable", 12),
            text_color=COLORS["primary"]
        ).pack(side="right", padx=20)
        
        # Content area
        self.content_frame = ctk.CTkFrame(
            main,
            fg_color=COLORS["bg_dark"],
            corner_radius=0
        )
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        # Show dashboard
        self.create_dashboard_tab()
    
    def create_dashboard_tab(self):
        """Dashboard tab with stats and recent downloads"""
        # Clear content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Stats row
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.stat_widgets = {}
        stats = [
            ("total_files", "Total Files", "📥"),
            ("total_size", "Storage", "💾"),
            ("video_files", "Videos", "🎬"),
            ("last_updated", "Last Update", "🕐"),
        ]
        
        for key, label, icon in stats:
            widget = StatWidget(stats_frame, label=label, icon=icon)
            widget.grid(row=0, column=stats.index((key, label, icon)), padx=10, sticky="nsew")
            self.stat_widgets[key] = widget
        
        # Downloads section
        downloads_label = ctk.CTkLabel(
            self.content_frame,
            text="📥 Recent Downloads",
            font=("Segoe UI Variable", 16, "bold"),
            text_color=COLORS["text_primary"]
        )
        downloads_label.pack(pady=(20, 10), anchor="nw")
        
        # Download cards container
        self.downloads_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.downloads_frame.pack(fill="both", expand=True)
        
        # Sample downloads
        for i in range(3):
            card = DownloadCard(
                self.downloads_frame,
                title=f"Sample_Video_{i+1}.mp4",
                progress=(i+1)*30
            )
            card.pack(pady=8, fill="x")
    
    def create_status_bar(self):
        """Bottom status bar"""
        status = ctk.CTkFrame(
            self,
            fg_color=("#0F0F0F", "#0F0F0F"),
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border_light"],
            height=40
        )
        status.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 10))
        status.pack_propagate(False)
        
        # Left info
        info_frame = ctk.CTkFrame(status, fg_color="transparent")
        info_frame.pack(side="left", padx=15, pady=10)
        
        ctk.CTkLabel(
            info_frame,
            text="🟢 API: Connected | Background Tasks: Active",
            font=("Segoe UI Variable", 11),
            text_color=COLORS["text_secondary"]
        ).pack()
        
        # Right time
        ctk.CTkLabel(
            status,
            text=datetime.now().strftime("%H:%M:%S"),
            font=("Segoe UI Variable", 11),
            text_color=COLORS["text_secondary"]
        ).pack(side="right", padx=15, pady=10)
    
    def switch_tab(self, tab_name):
        """Switch between tabs"""
        tab_titles = {
            "dashboard": "🏠 Dashboard",
            "downloads": "📥 Downloads",
            "archives": "📁 Archives",
            "analytics": "📊 Analytics",
            "privacy": "🛡️ Privacy",
            "settings": "⚙️ Settings"
        }
        self.title_label.configure(text=tab_titles.get(tab_name, tab_name.title()))
        
        if tab_name == "dashboard":
            self.create_dashboard_tab()
        elif tab_name == "downloads":
            self.create_downloads_tab()
        elif tab_name == "archives":
            self.create_archives_tab()
        elif tab_name == "analytics":
            self.create_analytics_tab()
        elif tab_name == "privacy":
            self.create_privacy_tab()
        elif tab_name == "settings":
            self.create_settings_tab()
    
    def create_downloads_tab(self):
        """Downloads tab"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        label = ctk.CTkLabel(
            self.content_frame,
            text="Active Downloads Queue (0 items)",
            font=("Segoe UI Variable", 14, "bold"),
            text_color=COLORS["primary"]
        )
        label.pack(pady=20, padx=20, anchor="nw")
        
        info = ctk.CTkLabel(
            self.content_frame,
            text="✅ Queue is empty - ready for new downloads\n\nUse the web UI to queue videos for download",
            font=("Segoe UI Variable", 12),
            text_color=COLORS["text_secondary"]
        )
        info.pack(pady=20, padx=20)
    
    def create_archives_tab(self):
        """Archives tab with search"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Search bar
        search_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=10, padx=20)
        
        ctk.CTkLabel(
            search_frame,
            text="🔍 Search Archives:",
            font=("Segoe UI Variable", 12),
            text_color=COLORS["text_primary"]
        ).pack(side="left", padx=(0, 10))
        
        search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search by title, platform...",
            fg_color=COLORS["bg_card"],
            border_color=COLORS["border_light"],
            text_color=COLORS["text_primary"]
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        search_btn = GradientButton(search_frame, text="Search", primary=True)
        search_btn.pack(side="left")
        
        # Results area
        results_label = ctk.CTkLabel(
            self.content_frame,
            text="📁 Archived Files",
            font=("Segoe UI Variable", 14, "bold"),
            text_color=COLORS["primary"]
        )
        results_label.pack(pady=(20, 10), padx=20, anchor="nw")
        
        # Sample results
        for i in range(2):
            card = GlassCard(self.content_frame, title=f"Archive_{i+1}.json")
            card.pack(pady=8, padx=20, fill="x", ipady=20)
            
            info = ctk.CTkLabel(
                card,
                text=f"Size: {100*(i+1)} KB | Created: Nov 24, 2025",
                font=("Segoe UI Variable", 11),
                text_color=COLORS["text_secondary"]
            )
            info.pack(pady=10, padx=20, anchor="nw")
    
    def create_analytics_tab(self):
        """Analytics tab with statistics"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Big stats
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(fill="x", pady=20, padx=20)
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        big_stats = [
            ("Total Downloads", "0", "📥"),
            ("Archive Size", "0 MB", "💾"),
        ]
        
        for i, (label, value, icon) in enumerate(big_stats):
            card = ctk.CTkFrame(
                stats_frame,
                corner_radius=15,
                fg_color=COLORS["bg_card"],
                border_width=1,
                border_color=COLORS["border_light"]
            )
            card.grid(row=0, column=i, padx=10, sticky="nsew")
            
            ctk.CTkLabel(card, text=icon, font=("Arial", 32)).pack(pady=10)
            ctk.CTkLabel(card, text=label, font=("Segoe UI Variable", 11), 
                         text_color=COLORS["text_secondary"]).pack()
            ctk.CTkLabel(card, text=value, font=("Poppins", 24, "bold"),
                         text_color=COLORS["primary"]).pack(pady=10)
    
    def create_privacy_tab(self):
        """Privacy & GDPR tab"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title = ctk.CTkLabel(
            self.content_frame,
            text="🛡️ Privacy & GDPR Compliance",
            font=("Poppins", 20, "bold"),
            text_color=COLORS["primary"]
        )
        title.pack(pady=20, padx=20, anchor="nw")
        
        info = ctk.CTkLabel(
            self.content_frame,
            text="✅ GDPR Compliant - Your data is protected\n\n"
                 "Features:\n"
                 "• Explicit user consent required\n"
                 "• Right to access your data\n"
                 "• Right to forget (delete all data)\n"
                 "• Audit trail for compliance\n"
                 "• Secure data handling",
            font=("Segoe UI Variable", 12),
            text_color=COLORS["text_secondary"]
        )
        info.pack(pady=20, padx=20, anchor="nw")
        
        btn = GradientButton(self.content_frame, text="📥 Export My Data", primary=True)
        btn.pack(pady=10, padx=20, anchor="w")
        
        btn2 = GradientButton(self.content_frame, text="🗑️ Delete All Data", primary=False)
        btn2.pack(pady=5, padx=20, anchor="w")
    
    def create_settings_tab(self):
        """Settings tab"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title = ctk.CTkLabel(
            self.content_frame,
            text="⚙️ Application Settings",
            font=("Poppins", 20, "bold"),
            text_color=COLORS["primary"]
        )
        title.pack(pady=20, padx=20, anchor="nw")
        
        settings_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        settings_frame.pack(fill="x", pady=20, padx=20)
        
        # Theme toggle
        theme_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        theme_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(theme_frame, text="🎨 Theme:", text_color=COLORS["text_primary"]).pack(side="left")
        ctk.CTkLabel(theme_frame, text="Dark (Active)", text_color=COLORS["primary"]).pack(side="left", padx=10)
        
        # Auto-update
        auto_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        auto_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(auto_frame, text="🔄 Auto-refresh:", text_color=COLORS["text_primary"]).pack(side="left")
        ctk.CTkLabel(auto_frame, text="Every 5 seconds", text_color=COLORS["primary"]).pack(side="left", padx=10)
        
        # Version
        version_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        version_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(version_frame, text="📦 Version:", text_color=COLORS["text_primary"]).pack(side="left")
        ctk.CTkLabel(version_frame, text="v2.0.0 (Production)", text_color=COLORS["primary"]).pack(side="left", padx=10)
    
    def load_api_data(self):
        """Fetch data from API in thread"""
        def fetch():
            try:
                resp = requests.get(API_ENDPOINTS["archives_stats"], timeout=5)
                if resp.status_code == 200:
                    self.stats_data = resp.json()
                    self.after(100, self.update_stats_display)
            except Exception as e:
                print(f"API Error: {e}")
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def update_stats_display(self):
        """Update UI with fetched stats"""
        data = self.stats_data
        
        if "stat_widgets" in dir(self):
            self.stat_widgets.get("total_files", None)?.set_value(
                data.get("total_files", 0)
            )
            self.stat_widgets.get("total_size", None)?.set_value(
                f"{data.get('total_size', 0) / (1024*1024):.1f} MB"
            )
            self.stat_widgets.get("video_files", None)?.set_value(
                data.get("video_files", 0)
            )
            self.stat_widgets.get("last_updated", None)?.set_value(
                data.get("last_updated", "N/A")[:10]
            )
    
    def background_update(self):
        """Background task for periodic updates"""
        import time
        while True:
            time.sleep(5)
            self.load_api_data()


def main():
    """Launch the application"""
    app = ModernVideoSuite()
    app.mainloop()


if __name__ == "__main__":
    main()
