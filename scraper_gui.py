import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import sys
import os
import sitemap_scraper
import logging
import queue
import subprocess
import time
import json
import requests
from typing import List

# Configure appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TextRedirector(object):
    def __init__(self, text_widget, tag="stdout"):
        self.text_widget = text_widget
        self.tag = tag
        self.queue = queue.Queue()
        self.after_id = None

    def write(self, str_val):
        self.queue.put(str_val)
        if self.after_id is None:
            self.after_id = self.text_widget.after(50, self.process_queue)

    def flush(self):
        pass

    def process_queue(self):
        try:
            while True:
                str_val = self.queue.get_nowait()
                self.text_widget.configure(state="normal")
                self.text_widget.insert("end", str_val, self.tag)
                self.text_widget.see("end")
                self.text_widget.configure(state="disabled")
        except queue.Empty:
            pass
        finally:
            self.after_id = None


class ScraperGUI(ctk.CTk):
    AI_PROVIDER_LABELS = {
        "codex": "Codex - ChatGPT plan (recommended)",
        "anthropic": "Claude API - usage billed",
        "none": "AI off - standard scoring",
    }

    def __init__(self):
        super().__init__()

        self.title("Sitemap Scraper v1.8.1")
        self.geometry("1200x900")
        
        self.last_scraped_file = None
        self.output_dir = os.getcwd()
        self.active_scraper = None
        self.analyzed_pages = []
        self.history_file = os.path.join(os.path.expanduser("~"), ".sitemap_scraper_history.json")
        self.settings_file = os.path.join(os.path.expanduser("~"), ".sitemap_scraper_settings.json")
        self.url_history = self.load_history()
        self.saved_settings = self.load_settings()
        self.public_ip = "Fetching..."  # Will be updated asynchronously
        self.init_ui_components()
        
        # Fetch public IP in background
        threading.Thread(target=self.fetch_public_ip, daemon=True).start()
        
    def fetch_public_ip(self):
        """Fetch public IP address from ipify API"""
        try:
            response = requests.get('https://api.ipify.org?format=json', timeout=5)
            if response.status_code == 200:
                ip_data = response.json()
                self.public_ip = ip_data.get('ip', 'Unknown')
            else:
                self.public_ip = 'Unable to fetch'
        except Exception as e:
            print(f"Error fetching public IP: {e}")
            self.public_ip = 'Unable to fetch'
        
        # Update UI on main thread
        self.after(0, lambda: self.ip_label.configure(text=f"Scraper IP: {self.public_ip}"))
    
    def load_history(self) -> list:
        """Load URL history from JSON file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    history = json.load(f)
                    return history if isinstance(history, list) else []
        except Exception as e:
            print(f"Error loading history: {e}")
        return []

    def save_history(self, url: str):
        """Save unique URL to history"""
        if not url:
            return
            
        # Move to top if exists, else add
        if url in self.url_history:
            self.url_history.remove(url)
        self.url_history.insert(0, url)
        
        # Keep max 20
        self.url_history = self.url_history[:20]
        
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.url_history, f)
            
            # Update combobox
            self.url_entry.configure(values=self.url_history)
        except Exception as e:
            print(f"Error saving history: {e}")
            
    def load_settings(self) -> dict:
        """Load saved settings (API key, etc.) from JSON file"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    return settings if isinstance(settings, dict) else {}
        except Exception as e:
            print(f"Error loading settings: {e}")
        return {}

    def save_settings(self):
        """Save current settings to JSON file"""
        try:
            settings = {
                'api_key': self.api_key_entry.get().strip(),
                'ai_provider': self._selected_ai_provider(),
            }
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def init_ui_components(self): # Helper to organize init
        pass
        
        # Grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # --- Header ---
        self.header_frame = ctk.CTkFrame(self)
        self.header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.header_frame, text="Sitemap Scraper & Analyzer", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=5)
        
        self.desc_label = ctk.CTkLabel(self.header_frame, text="Advanced business content extraction with AI summarization.", text_color="#AAAAAA")
        self.desc_label.pack(pady=(0, 5))
        
        # IP Address Display
        self.ip_label = ctk.CTkLabel(self.header_frame, text=f"Scraper IP: {self.public_ip}", text_color="#4CAF50", font=ctk.CTkFont(size=12, weight="bold"))
        self.ip_label.pack(pady=(0, 10))

        # --- Controls ---
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        # Row 0: URL & Folder
        self.url_label = ctk.CTkLabel(self.controls_frame, text="Website URL:")
        self.url_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        # self.url_entry = ctk.CTkEntry(self.controls_frame, width=400, placeholder_text="example.com")
        self.url_entry = ctk.CTkComboBox(self.controls_frame, width=400, values=self.url_history)
        self.url_entry.set("") # Clear default selection if empty or let it handle it
        if self.url_history:
             self.url_entry.set(self.url_history[0]) 
             
        self.url_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        self.folder_btn = ctk.CTkButton(self.controls_frame, text="📂 Output Folder", width=120, command=self.select_output_folder)
        self.folder_btn.grid(row=0, column=2, padx=10, pady=10)

        # Row 1: Output folder path (read-only, full width)
        self.folder_path_label = ctk.CTkLabel(self.controls_frame, text="Output Folder:")
        self.folder_path_label.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="w")

        self.folder_path_entry = ctk.CTkEntry(self.controls_frame, width=400, state="disabled", text_color="#FFFFFF", font=("Consolas", 11))
        self.folder_path_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=(0, 10), sticky="ew")
        self.folder_path_entry.configure(state="normal")
        self.folder_path_entry.insert(0, self.output_dir)
        self.folder_path_entry.configure(state="disabled")
        
        self.controls_frame.grid_columnconfigure(1, weight=1)

        # Row 2: Initial Logic settings (kept for backend logic, but hidden from primary view if irrelevant or defaults)
        self.target_label = ctk.CTkLabel(self.controls_frame, text="Custom Top Pages:")
        self.target_label.grid(row=2, column=0, padx=10, pady=10, sticky="w")
        
        self.num_pages_entry = ctk.CTkEntry(self.controls_frame, width=60)
        self.num_pages_entry.insert(0, "10")
        self.num_pages_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        
        saved_provider = self.saved_settings.get('ai_provider', 'codex')
        if saved_provider not in self.AI_PROVIDER_LABELS:
            saved_provider = 'codex'
        self.ai_provider_var = ctk.StringVar(value=self.AI_PROVIDER_LABELS[saved_provider])
        self.ai_provider_menu = ctk.CTkComboBox(
            self.controls_frame,
            width=300,
            values=list(self.AI_PROVIDER_LABELS.values()),
            variable=self.ai_provider_var,
            command=self.on_ai_provider_changed,
            state="readonly",
        )
        self.ai_provider_menu.grid(row=2, column=2, padx=10, pady=10, sticky="w")

        # Row 3: API Key
        self.api_key_label = ctk.CTkLabel(self.controls_frame, text="Anthropic API Key:")
        self.api_key_label.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="w")

        self.api_key_entry = ctk.CTkEntry(self.controls_frame, width=400, show="*", placeholder_text="sk-ant-...")
        self.api_key_entry.grid(row=3, column=1, padx=10, pady=(0, 10), sticky="ew")

        # Load saved API key
        saved_key = self.saved_settings.get('api_key', '')
        if saved_key:
            self.api_key_entry.insert(0, saved_key)

        self.api_key_toggle = ctk.CTkButton(self.controls_frame, text="Show", width=60, command=self.toggle_api_key_visibility)
        self.api_key_toggle.grid(row=3, column=2, padx=10, pady=(0, 10), sticky="w")
        self._api_key_visible = False
        self.on_ai_provider_changed(self.ai_provider_var.get())

        # Row 4: Shopify Mode toggle
        self.shopify_mode_var = ctk.BooleanVar(value=False)
        self.shopify_switch = ctk.CTkSwitch(
            self.controls_frame,
            text="Shopify Mode (skip product pages)",
            variable=self.shopify_mode_var
        )
        self.shopify_switch.grid(row=4, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="w")

        # Row 5: Action Buttons
        self.button_row = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        self.button_row.grid(row=5, column=0, columnspan=3, pady=20)

        self.start_button = ctk.CTkButton(self.button_row, text="Start Analysis & Preview", command=self.start_analysis_flow, fg_color="#3B8ED0", width=200, height=40, font=("Arial", 14, "bold"))
        self.start_button.pack(side="left", padx=10)

        self.cancel_button = ctk.CTkButton(self.button_row, text="Cancel Scrape", command=self.cancel_scrape, fg_color="#D32F2F", width=150, height=40, font=("Arial", 14, "bold"))
        self.cancel_button.pack(side="left", padx=10)
        self.cancel_button.configure(state="disabled")


        # --- DECISION PANEL (Hidden Initially) ---
        self.decision_frame = ctk.CTkFrame(self, fg_color="#2B2B2B", border_color="#3B8ED0", border_width=2)
        self.decision_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.decision_frame.grid_remove() # Hide initially

        ctk.CTkLabel(self.decision_frame, text="Analysis Complete", font=("Arial", 18, "bold"), text_color="#3B8ED0").pack(pady=(15, 5))
        
        self.decision_info_label = ctk.CTkLabel(self.decision_frame, text="Found 0 total pages.", font=("Arial", 14))
        self.decision_info_label.pack(pady=5)
        
        # 0 = custom top-N field, positive values = fixed top-N presets,
        # -1 = core pages only, -2 = every sitemap item.
        self.radio_var = ctk.IntVar(value=0)
        self.radio_frame = ctk.CTkFrame(self.decision_frame, fg_color="transparent")
        self.radio_frame.pack(pady=10)

        self.radio_custom = ctk.CTkRadioButton(self.radio_frame, text="Scrape Top 10 Priority Pages", variable=self.radio_var, value=0)
        self.radio_custom.pack(anchor="w", pady=4)

        self.radio_top_100 = ctk.CTkRadioButton(self.radio_frame, text="Scrape Top 100 Priority Pages", variable=self.radio_var, value=100)
        self.radio_top_100.pack(anchor="w", pady=4)

        self.radio_top_500 = ctk.CTkRadioButton(self.radio_frame, text="Scrape Top 500 Priority Pages", variable=self.radio_var, value=500)
        self.radio_top_500.pack(anchor="w", pady=4)
        
        self.radio_no_blog = ctk.CTkRadioButton(self.radio_frame, text="Scrape Core Pages Only", variable=self.radio_var, value=-1)
        self.radio_no_blog.pack(anchor="w", pady=4)
        
        self.radio_all = ctk.CTkRadioButton(self.radio_frame, text="Scrape EVERYTHING", variable=self.radio_var, value=-2)
        self.radio_all.pack(anchor="w", pady=4)
        
        self.proceed_btn = ctk.CTkButton(self.decision_frame, text="Preview & Scrape >>", command=self.show_preview_dialog, fg_color="#2CC985", height=35, font=("Arial", 12, "bold"))
        self.proceed_btn.pack(pady=(10, 20))


        # --- Output Log & Summary ---
        self.tabs = ctk.CTkTabview(self)
        self.tabs.grid(row=3, column=0, padx=20, pady=(10, 20), sticky="nsew")
        
        self.tab_log = self.tabs.add("Processing Log")
        self.tab_verify = self.tabs.add("Output Check") # New Tab
        self.tab_summary = self.tabs.add("Business Summary")
        
        # --- VERIFICATION TAB SETUP ---
        self.tab_verify.grid_columnconfigure(0, weight=1)
        self.tab_verify.grid_columnconfigure(1, weight=1)
        self.tab_verify.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(self.tab_verify, text="Raw Content", font=("Arial", 14, "bold"), text_color="#FF5555").grid(row=0, column=0, pady=5)
        ctk.CTkLabel(self.tab_verify, text="Cleaned Content", font=("Arial", 14, "bold"), text_color="#55FF55").grid(row=0, column=1, pady=5)
        
        self.verify_raw = ctk.CTkTextbox(self.tab_verify, font=("Consolas", 11))
        self.verify_raw.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        
        self.verify_clean = ctk.CTkTextbox(self.tab_verify, font=("Consolas", 11))
        self.verify_clean.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        
        self.verify_status = ctk.CTkLabel(self.tab_verify, text="Waiting for data...", text_color="gray")
        self.verify_status.grid(row=2, column=0, columnspan=2, pady=5)
        
        # Log Textbox
        self.log_textbox = ctk.CTkTextbox(self.tab_log, font=ctk.CTkFont(family="Consolas", size=12))
        self.log_textbox.pack(expand=True, fill="both")
        self.log_textbox.configure(state="disabled")
        
        # Summary Textbox
        self.summary_textbox = ctk.CTkTextbox(self.tab_summary, font=ctk.CTkFont(family="Georgia", size=14), wrap="word")
        self.summary_textbox.pack(expand=True, fill="both", padx=20, pady=20)
        self.summary_textbox.insert("1.0", "Business summary will appear here after scraping...")
        self.summary_textbox.configure(state="disabled")

        # Redirect stdout/stderr
        self.redirector = TextRedirector(self.log_textbox)
        sys.stdout = self.redirector
        sys.stderr = self.redirector
        
        self.stop_event = threading.Event()

    def _selected_ai_provider(self) -> str:
        selected_label = self.ai_provider_var.get() if hasattr(self, 'ai_provider_var') else ''
        for provider, label in self.AI_PROVIDER_LABELS.items():
            if selected_label == label:
                return provider
        return 'codex'

    def on_ai_provider_changed(self, _selection=None):
        """Only show the API-key controls when the usage-billed Claude API is selected."""
        if not hasattr(self, 'api_key_entry'):
            return
        widgets = (self.api_key_label, self.api_key_entry, self.api_key_toggle)
        if self._selected_ai_provider() == 'anthropic':
            for widget in widgets:
                widget.grid()
        else:
            for widget in widgets:
                widget.grid_remove()
    
    def toggle_api_key_visibility(self):
        """Toggle showing/hiding the API key"""
        if self._api_key_visible:
            self.api_key_entry.configure(show="*")
            self.api_key_toggle.configure(text="Show")
            self._api_key_visible = False
        else:
            self.api_key_entry.configure(show="")
            self.api_key_toggle.configure(text="Hide")
            self._api_key_visible = True

    def cancel_scrape(self):
        """Signal the scraping thread to stop"""
        self.stop_event.set()
        self.cancel_button.configure(state="disabled", text="Cancelling...")
        print("\n--- Cancel requested. Stopping after current page... ---")

    def select_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir = folder
            # Update the read-only path field
            self.folder_path_entry.configure(state="normal")
            self.folder_path_entry.delete(0, "end")
            self.folder_path_entry.insert(0, folder)
            self.folder_path_entry.configure(state="disabled")
            
            # Update active scraper if it exists
            if self.active_scraper:
                self.active_scraper.set_output_directory(folder)

    def start_analysis_flow(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL")
            return
        
        # Reset UI
        self.decision_frame.grid_remove()
        
        # Save to history
        self.save_history(url)
        
        try:
            limit = int(self.num_pages_entry.get())
        except:
            limit = 10
            
        print(f"\n--- Starting Analysis for {url} ---")

        # Enable cancellation during analysis
        self.stop_event.clear()
        self.cancel_button.configure(state="normal", text="Cancel Scrape")

        # Run analysis in thread to keep UI responsive
        thread = threading.Thread(target=self.run_analysis_logic, args=(url, limit))
        thread.daemon = True
        thread.start()
        
    def run_analysis_logic(self, url, limit):
        try:
            self.start_button.configure(state="disabled", text="Analyzing...")

            # Initialize Scraper
            ai_provider = self._selected_ai_provider()
            shopify_mode = self.shopify_mode_var.get()
            entered_key = self.api_key_entry.get().strip() or None

            # Save the provider choice (and the optional legacy API key) for next session.
            self.save_settings()

            self.active_scraper = sitemap_scraper.SitemapScraper(
                url,
                use_claude_api=ai_provider == 'anthropic',
                shopify_mode=shopify_mode,
                skip_products=shopify_mode,
                output_dir=self.output_dir,
                api_key=entered_key,
                ai_provider=ai_provider,
                ai_candidate_limit=max(60, limit * 3),
            )
            # Share the stop_event so the scraper can check it inside its loops
            self.active_scraper.stop_event = self.stop_event

            # Resolve the sitemap URL properly (adds https://, tries common paths)
            if not url.endswith('xml'):
                url = sitemap_scraper.find_sitemap_url(url)
            elif not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            self.active_scraper.sitemap_url = url

            # Auto-detect Shopify and prompt user if toggle is off
            if not shopify_mode:
                print("Detecting site type...")
                site_info = self.active_scraper.detect_site_type()
                print(f"  Type: {site_info.get('type')}, Platform: {site_info.get('platform')}, Confidence: {site_info.get('confidence')}")
                if site_info.get('indicators'):
                    print(f"  Indicators: {', '.join(site_info['indicators'])}")
                if site_info.get('type') == 'ecommerce':
                    platform = site_info.get('platform') or 'E-commerce'
                    confidence = site_info.get('confidence', 'unknown')
                    indicators = ', '.join(site_info.get('indicators', []))
                    print(f"Detected: {platform} site (confidence: {confidence})")

                    # Ask user on main thread and wait for response
                    user_response = [None]
                    response_event = threading.Event()

                    def ask_shopify():
                        user_response[0] = messagebox.askyesno(
                            f"{platform} Site Detected",
                            f"This appears to be a {platform} site.\n\n"
                            f"Confidence: {confidence.upper()}\n"
                            f"Indicators: {indicators}\n\n"
                            f"Enable Shopify Mode to skip individual product pages?\n"
                            f"(Collections, blog articles, and core pages will still be scraped)"
                        )
                        response_event.set()

                    self.after(0, ask_shopify)
                    response_event.wait()

                    if user_response[0]:
                        print("Shopify Mode enabled by user.")
                        self.active_scraper.shopify_mode = True
                        self.active_scraper.skip_products = True
                        self.after(0, lambda: self.shopify_mode_var.set(True))
                    else:
                        print("User declined Shopify Mode.")

            # 1. Parse Sitemap
            if self.stop_event.is_set():
                print("\n--- Analysis cancelled ---")
                return
            print("Fetching sitemap...")
            pages = self.active_scraper.parse_sitemap(url)

            # 2. Critical Pages
            if self.stop_event.is_set():
                print("\n--- Analysis cancelled ---")
                return
            pages = self.active_scraper.ensure_critical_pages_included(pages)

            # 3. Calculate Importance
            if self.stop_event.is_set():
                print("\n--- Analysis cancelled ---")
                return
            self.analyzed_pages = self.active_scraper.calculate_page_importance(pages)

            # 4. Calculate Stats (using scraper's blog detection logic)
            total_pages = len(self.analyzed_pages)
            regular_pages = sum(1 for p in self.analyzed_pages if not self.active_scraper._is_blog_post(p))
            blog_pages = total_pages - regular_pages

            # 5. Fetch page titles for top 50 pages (for preview display)
            if self.stop_event.is_set():
                print("\n--- Analysis cancelled ---")
                return
            print("\nFetching page titles for preview...")
            error_count, error_pages = self.fetch_page_titles(self.analyzed_pages[:50])

            if self.stop_event.is_set():
                print("\n--- Analysis cancelled ---")
                return

            # Store error info for later use
            self.preview_error_count = error_count
            self.preview_error_pages = error_pages

            # Update UI (Main Thread)
            self.after(0, lambda: self.show_decision_panel(total_pages, regular_pages, blog_pages, limit))

        except Exception as e:
            if not self.stop_event.is_set():
                print(f"Analysis Error: {e}")
                messagebox.showerror("Analysis Error", str(e))
        finally:
            self.after(0, lambda: self.start_button.configure(state="normal", text="Start Analysis & Preview"))
            self.after(0, lambda: self.cancel_button.configure(state="disabled", text="Cancel Scrape"))

    def show_decision_panel(self, total_pages, regular_pages, blog_pages, limit):
        breakdown_text = f"Found {total_pages} total items.\n" 
        breakdown_text += f"• {regular_pages} Core Pages\n"
        breakdown_text += f"• {blog_pages} Blog/News Posts"
        
        self.decision_info_label.configure(text=breakdown_text)
        
        self.radio_custom.configure(text=f"Scrape Top {limit} Priority Pages")
        self.radio_no_blog.configure(text=f"Scrape Core Pages Only ({regular_pages} pages)")
        self.radio_all.configure(text=f"Scrape EVERYTHING ({total_pages} pages)")
        
        self.decision_frame.grid()
        self.start_button.configure(state="normal", text="Restart Analysis")

    def fetch_page_titles(self, pages):
        """Fetch <title> tags for preview display and detect HTTP errors"""
        import requests
        from bs4 import BeautifulSoup
        
        error_count = 0
        error_pages = []
        
        for i, page in enumerate(pages):
            # Check for cancellation
            if self.stop_event.is_set():
                print(f"  Title fetch cancelled after {i} pages.")
                break

            try:
                response = requests.get(
                    page.url,
                    timeout=5,
                    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                )
                page.status_code = response.status_code
                
                # Check for HTTP errors
                if response.status_code in [403, 401, 503, 502, 500]:
                    page.error = f"HTTP {response.status_code}"
                    page.title = f"⚠️ Error {response.status_code}"
                    error_count += 1
                    error_pages.append((page.url, response.status_code))
                    continue
                    
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')
                title_tag = soup.find('title')
                page.title = title_tag.text.strip() if title_tag else page.url.split('/')[-1] or 'Homepage'
                page.error = None
                
            except requests.exceptions.HTTPError as e:
                # Capture HTTP errors
                status = e.response.status_code if hasattr(e, 'response') and e.response else 'Unknown'
                page.status_code = status
                page.error = f"HTTP {status}"
                page.title = f"⚠️ Error {status}"
                error_count += 1
                error_pages.append((page.url, status))
                
            except requests.exceptions.Timeout:
                page.error = "Timeout"
                page.title = "⚠️ Timeout"
                error_count += 1
                error_pages.append((page.url, "Timeout"))
                
            except Exception as e:
                page.error = str(e)
                page.title = page.url.split('/')[-1] or 'Homepage'
            
            if (i + 1) % 10 == 0:
                print(f"  Fetched {i + 1}/{len(pages)} titles...")
        
        print(f"  Fetched {len(pages)} titles total")
        
        # Report errors
        if error_count > 0:
            print(f"\n⚠️  WARNING: {error_count}/{len(pages)} pages returned errors:")
            for url, status in error_pages[:10]:  # Show first 10
                print(f"    • {url} - {status}")
            if len(error_pages) > 10:
                print(f"    ... and {len(error_pages) - 10} more errors")
        
        return error_count, error_pages

    def get_selected_target_pages(self):
        """Resolve the decision-panel choice to a page list and readable description."""
        choice = self.radio_var.get()
        if choice == -1:
            pages = [p for p in self.analyzed_pages if not self.active_scraper._is_blog_post(p)]
            return pages, "CORE PAGES ONLY"
        if choice == -2:
            return self.analyzed_pages, "EVERYTHING"

        if choice == 0:
            try:
                limit = max(1, int(self.num_pages_entry.get()))
            except (TypeError, ValueError):
                limit = 10
        else:
            limit = max(1, int(choice))
        return self.analyzed_pages[:limit], f"TOP {limit} PRIORITY PAGES"

    def show_preview_dialog(self):
        """Show preview of pages to be scraped with scores and titles"""
        target_list, _description = self.get_selected_target_pages()
        
        # Check for critical errors
        has_critical_errors = False
        error_message = ""
        
        if hasattr(self, 'preview_error_count') and self.preview_error_count > 0:
            error_pages = getattr(self, 'preview_error_pages', [])
            
            # Check if root URL (first page) has errors
            root_has_error = False
            if len(self.analyzed_pages) > 0:
                first_page = self.analyzed_pages[0]
                if hasattr(first_page, 'error') and first_page.error:
                    root_has_error = True
            
            # Check error percentage
            error_percentage = (self.preview_error_count / min(50, len(self.analyzed_pages))) * 100
            
            # Critical if: root has error OR more than 50% errors
            if root_has_error:
                has_critical_errors = True
                error_message = f"🚨 CRITICAL: Root URL returned error: {first_page.error}\n\nThe website is blocking access. Scraping will fail."
            elif error_percentage >= 50:
                has_critical_errors = True
                error_message = f"🚨 CRITICAL: {self.preview_error_count}/{min(50, len(self.analyzed_pages))} pages ({error_percentage:.0f}%) returned errors.\n\nThe website appears to be blocking automated access."
            else:
                error_message = f"⚠️ Warning: {self.preview_error_count}/{min(50, len(self.analyzed_pages))} pages returned errors.\n\nSome pages may fail during scraping."
        
        # Create modal dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Preview: {len(target_list)} Pages to Scrape")
        dialog.geometry("1000x700")  # Increase height to accommodate error message
        dialog.grab_set()  # Make modal
        
        # Error warning (if any)
        if error_message:
            error_frame = ctk.CTkFrame(dialog, fg_color="#8B0000" if has_critical_errors else "#8B6914")
            error_frame.pack(fill="x", padx=20, pady=(10, 5))
            
            error_label = ctk.CTkLabel(
                error_frame,
                text=error_message,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="white",
                wraplength=900,
                justify="left"
            )
            error_label.pack(padx=15, pady=10)
        
        # Header
        header_label = ctk.CTkLabel(
            dialog,
            text=f"Pages to scrape: {len(target_list)}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        header_label.pack(pady=10)
        
        # Scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(dialog, width=950, height=480)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Header row
        header_text = f"{'Score':<8} {'Title':<45} {'URL'}"
        header = ctk.CTkLabel(
            scroll_frame,
            text=header_text,
            font=("Consolas", 11, "bold"),
            anchor="w"
        )
        header.pack(fill="x", padx=5, pady=(5, 10))
        
        # Separator
        separator = ctk.CTkLabel(scroll_frame, text="="*120, anchor="w")
        separator.pack(fill="x", padx=5)
        
        # List pages
        for i, page in enumerate(target_list, 1):
            score = int(page.score if hasattr(page, 'score') else 0)
            title = page.title if hasattr(page, 'title') and page.title else 'Unknown'
            
            # Truncate title if too long
            title_display = title[:45] + '...' if len(title) > 45 else title.ljust(45)
            
            # Determine color based on error status and score
            if hasattr(page, 'error') and page.error:
                color = "#FF0000"  # Bright red for errors
            elif score >= 500:
                color = "#4CAF50"  # Green (navigation)
            elif score >= 0:
                color = "#FFC107"  # Yellow (regular)
            else:
                color = "#F44336"  # Red (low priority/blog)
            
            page_text = f"{score:<8} {title_display} {page.url}"
            
            page_label = ctk.CTkLabel(
                scroll_frame,
                text=page_text,
                font=("Consolas", 9),
                anchor="w",
                text_color=color
            )
            page_label.pack(fill="x", padx=5, pady=1)
        
        # Buttons
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=15)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            width=150,
            command=dialog.destroy
        )
        cancel_btn.pack(side="left", padx=10)
        
        proceed_btn = ctk.CTkButton(
            button_frame,
            text="Proceed with Scraping" if not has_critical_errors else "Cannot Proceed (Critical Errors)",
            width=250,
            command=lambda: [dialog.destroy(), self.execute_scrape_choice()],
            state="normal" if not has_critical_errors else "disabled",
            fg_color="#2CC985" if not has_critical_errors else "#555555"
        )
        proceed_btn.pack(side="left", padx=10)


    def execute_scrape_choice(self):
        # Check if the requested AI provider failed to connect.
        requested_provider = self._selected_ai_provider()
        if requested_provider != 'none' and not self.active_scraper.ai_enabled:
            provider_name = self.AI_PROVIDER_LABELS[requested_provider]
            response = messagebox.askyesno(
                "AI Provider Not Connected",
                f"{provider_name} is selected but is not connected.\n\n"
                "For Codex, run 'codex login' and sign in with ChatGPT.\n"
                "For Claude API, enter a valid Anthropic API key.\n\n"
                "Without AI, you will not get:\n"
                "  - AI-powered page scoring\n"
                "  - Business summary generation\n\n"
                "Scrape anyway with standard scoring?"
            )
            if not response:
                print("Scraping cancelled - AI provider not connected.")
                return

        target_list, description = self.get_selected_target_pages()
        print(f"\nProceeding with {description}: {len(target_list)} pages...")

        # COST VALIDATION - only the legacy Anthropic API is usage billed.
        if self.active_scraper.use_claude_api and self.active_scraper.claude_client:
            cost_estimate = self.active_scraper.estimate_claude_cost(len(target_list))
            estimated_total = cost_estimate['total_cost']
            
            # HARD LIMIT: $1.20
            if estimated_total > 1.20:
                messagebox.showerror(
                    "Cost Limit Exceeded",
                    f"Estimated Claude API cost: ${estimated_total:.4f}\n\n"
                    f"This exceeds the hard limit of $1.20!\n"
                    f"Scraping cancelled.\n\n"
                    f"Please disable Claude API or reduce page count."
                )
                print(f"\n❌ Scraping cancelled - estimated cost ${estimated_total:.4f} exceeds $1.20 limit")
                return
            
            # WARNING: $1.00
            elif estimated_total > 1.00:
                response = messagebox.askyesno(
                    "High Cost Warning",
                    f"Estimated Claude API cost: ${estimated_total:.4f}\n\n"
                    f"This exceeds $1.00!\n\n"
                    f"Do you want to proceed?"
                )
                if not response:
                    print(f"\n❌ Scraping cancelled by user - estimated cost ${estimated_total:.4f}")
                    return
            
            # Display estimate
            print(f"\nClaude API estimated cost: ${estimated_total:.4f}")
            
        self.decision_frame.grid_remove()
        self.start_button.configure(state="disabled")
        self.stop_event.clear()
        self.cancel_button.configure(state="normal", text="Cancel Scrape")

        thread = threading.Thread(target=self.run_scraping_step, args=(target_list,))
        thread.daemon = True
        thread.start()

        # Switch back to log to watch progress
        self.tabs.set("Processing Log")

    def run_scraping_step(self, pages_to_scrape):
        try:
            def progress_cb(url, i, total, raw, clean):
                # Update Verify Tab with side-by-side raw/clean content
                self.after(0, lambda: self.update_verify_tab(url, raw, clean))

            # Directly call scrape_pages on the existing scraper instance
            # Note: scrape_pages expects a list of PageInfo objects
            results = self.active_scraper.scrape_pages(pages_to_scrape, on_progress_callback=progress_cb, stop_event=self.stop_event)
            
            print(f"\nScraping completed! {len(results)} pages processed")
            
            # Generate Business Summary
            summary = self.active_scraper.generate_business_summary(pages_to_scrape, results)
            
            # Create Markdown (Overwrite with summary included)
            self.active_scraper.create_markdown_summary(pages_to_scrape, results, output_dir=self.output_dir, business_summary=summary)
            
            if summary:
                self.after(0, lambda: self.update_summary_tab(summary))
                
            print("\nDONE! Output saved to folder.")
            
            # Display Claude API cost if used
            if self.active_scraper.use_claude_api and self.active_scraper.claude_client:
                cost_info = self.active_scraper.calculate_actual_claude_cost()
                if cost_info['total_cost'] > 0:
                    print(f"\n{'='*60}")
                    print(f"CLAUDE API USAGE SUMMARY")
                    print(f"{'='*60}")
                    print(f"Input tokens:  {self.active_scraper.claude_input_tokens_used:,}")
                    print(f"Output tokens: {self.active_scraper.claude_output_tokens_used:,}")
                    print(f"Input cost:    ${cost_info['input_cost']:.4f}")
                    print(f"Output cost:   ${cost_info['output_cost']:.4f}")
                    print(f"TOTAL COST:    ${cost_info['total_cost']:.4f}")
                    print(f"{'='*60}\n")
            
            self.after(0, lambda: self.open_output_folder())
            
        except Exception as e:
            if "Stopped by user" in str(e) or "Cancelled" in str(e):
                print("\n--- Scrape cancelled by user ---")
            else:
                print(f"Scrape Error: {e}")
        finally:
            self.after(0, lambda: self.start_button.configure(state="normal", text="Start Analysis & Preview"))
            self.after(0, lambda: self.cancel_button.configure(state="disabled", text="Cancel Scrape"))

    def update_verify_tab(self, url, raw, clean):
        """Update the verification tab with raw and cleaned content"""
        try:
            self.verify_status.configure(text=f"Viewing: {url}")
            
            # Update raw content
            self.verify_raw.configure(state="normal")
            self.verify_raw.delete("1.0", "end")
            self.verify_raw.insert("1.0", raw[:5000] if raw else "No raw content")  # Limit to 5000 chars
            self.verify_raw.configure(state="disabled")
            
            # Update cleaned content
            self.verify_clean.configure(state="normal")
            self.verify_clean.delete("1.0", "end")
            self.verify_clean.insert("1.0", clean[:5000] if clean else "No cleaned content")  # Limit to 5000 chars
            self.verify_clean.configure(state="disabled")
        except Exception as e:
            print(f"Error updating verify tab: {e}")

    def update_summary_tab(self, text):
        self.summary_textbox.configure(state="normal")
        self.summary_textbox.delete("1.0", "end")
        self.summary_textbox.insert("1.0", text)
        self.summary_textbox.configure(state="disabled")
        self.tabs.set("Business Summary")

    def open_output_folder(self):
        if sys.platform == 'win32':
            os.startfile(self.output_dir)
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', self.output_dir])
        else:
            subprocess.Popen(['xdg-open', self.output_dir])

def msg_is_blog(page):
    # Helper to match logic in scraper if needed, or just use property if avail
    # PageInfo object from sitemap_scraper has is_post
    if hasattr(page, 'is_post'):
        return page.is_post
    return False

if __name__ == "__main__":
    app = ScraperGUI()
    app.mainloop()
