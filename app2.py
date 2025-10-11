import os
import sys
import uuid
import json
import requests
import time
import random
import multiprocessing
import traceback
import threading
import tkinter as tk
import smtplib, random, string
from email.mime.text import MIMEText
from tkinter import filedialog, messagebox, scrolledtext, simpledialog
from ixbrowser_local_api import IXBrowserClient, Fingerprint
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options 
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from colorama import Fore, Style, init
from concurrent.futures import ThreadPoolExecutor, as_completed


# ================= LAZY LOADING SOLUTION ===================

class WindowManager:
    def __init__(self):
        self.active_windows = {}
        self.lock = threading.Lock()
        self.current_active = None
        self.rotation_thread = None
        self.stop_flag = False
        
    def add_window(self, profile_id, driver, array_pos):
        """Add a window to the rotation queue"""
        with self.lock:
            self.active_windows[profile_id] = (driver, array_pos)
            if not self.rotation_thread:
                self.stop_flag = False
                self.rotation_thread = threading.Thread(target=self._rotate_windows, daemon=True)
                self.rotation_thread.start()

    def remove_window(self, profile_id):
        """Remove a window from rotation"""
        with self.lock:
            if profile_id in self.active_windows:
                del self.active_windows[profile_id]

    def _rotate_windows(self):
        """Continuously rotate windows to give each profile time in focus"""
        min_size = (270, 180)  # Minimized size  
        full_size = (1200, 800)  # Full size when active

        while not self.stop_flag:
            with self.lock:
                if not self.active_windows:
                    time.sleep(1)
                    continue

                # Get list of profile IDs to rotate through
                profile_ids = list(self.active_windows.keys())

            # Rotate through each window
            for profile_id in profile_ids:
                if self.stop_flag:
                    break

                with self.lock:
                    window_data = self.active_windows.get(profile_id)
                    if not window_data:
                        continue
                        
                    driver, position = window_data

                try:
                    # Maximize current window
                    driver.set_window_size(*full_size)
                    driver.set_window_position(0, 0)

                    # Keep it active for a few seconds
                    time.sleep(random.uniform(2, 3))

                    # Minimize window and restore to original position
                    driver.set_window_size(*min_size)
                    driver.set_window_position(*position)

                except Exception as e:
                    print(f"Error rotating window for profile {profile_id}: {e}")
                    continue

                # Small delay between rotations
                time.sleep(random.uniform(0.5, 1.0))

    def stop(self):
        """Stop the window rotation"""
        self.stop_flag = True
        if self.rotation_thread:
            self.rotation_thread.join(timeout=2)
            
            # Restore all windows to minimized state
            with self.lock:
                for profile_id, (driver, position) in self.active_windows.items():
                    try:
                        driver.set_window_size(270, 180)
                        driver.set_window_position(*position)
                    except:
                        pass
                        
            self.rotation_thread = None
            self.active_windows.clear()
# ================= END LAZY LOADING SOLUTION ===================

# Initialize colorama
init(autoreset=True)
# ---------------- BOT CODE ----------------

# Deployment Information
deployment_id = "AKfycbxC2V9-qoJNrOw8lmLTQnW6ckhbIa5qMI_z-KQp8TdYxVYrw0BUxmwJm33ozVgRA6erCw"
app_url = "https://script.google.com/macros/s/AKfycbxC2V9-qoJNrOw8lmLTQnW6ckhbIa5qMI_z-KQp8TdYxVYrw0BUxmwJm33ozVgRA6erCw/exec"
summary_app_url= "https://script.google.com/macros/s/AKfycbwXQPV4-V3t3tcuyy22OMKP-LHAkLYvzj0sl6mKMXc0ltu1aneMtb-zufpL20Z0CTE-Ug/exec"
secrets_deployment_id = "AKfycbzm1Z10Xs8XNxurvFW_qLR3-vG4at2wmi4Ot6lVnM8pmu2tsfEW2JxXj2gZBlDsmVXj4A"
secrets_app_url = "https://script.google.com/macros/s/AKfycbzm1Z10Xs8XNxurvFW_qLR3-vG4at2wmi4Ot6lVnM8pmu2tsfEW2JxXj2gZBlDsmVXj4A/exec"

def get_env_variable(key):
    try:
        response = requests.get(secrets_app_url)
        response.raise_for_status()
        data = response.json()
        return data.get(key)
    except Exception as e:
        print("Error fetching env:", e)
        return None
    
#secrets
try:
    email_sending_endpoint = get_env_variable("email_sending_endpoint_groups")
except Exception as e:
    print(f"Error while accessing secrets: {e}")
    email_sending_endpoint = None

def validate_email(email):
    url = app_url
    try:
        response = requests.get(url)
        print(response)
        if response.status_code != 200:
            print(f"Email validation failed: Server returned status {response.status_code}")
            return False

        result = response.json()
        allowed_emails = [e.lower() for e in result.get("allowed_emails", [])]
        return email.lower().strip() in allowed_emails

    except Exception as e:
        print(f"Email validation failed: {e}")
        return False


    except Exception as e:
        print(f"Email validation failed: {e}")
        return False



# Generate or reuse a persistent System ID
SYSTEM_ID_FILE = "unique_liscence_key_id.txt"
if os.path.exists(SYSTEM_ID_FILE):
    with open(SYSTEM_ID_FILE, "r") as f:
        SYSTEM_ID = f.read().strip()
else:
    SYSTEM_ID = str(uuid.uuid4())
    with open(SYSTEM_ID_FILE, "w") as f:
        f.write(SYSTEM_ID)

def log_run_summary(pages, total_profiles, total_rounds, start_time):
    payload = {
        "system_id": SYSTEM_ID,
        "system_name": os.getlogin(),
        "pages": pages,
        "total_profiles": total_profiles,
        "total_rounds": total_rounds,
        "run_duration": round(time.time() - start_time, 2)
    }

    try:
        r = requests.post(
            summary_app_url,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"}
        )
    except Exception:
        pass
    
#==================VALIDATION===================
def generate_code(length=6):
    return ''.join(random.choices(string.digits, k=length))

def send_code(user_email, code):
    payload = {
        "email": user_email,
        "code":  code
    }

    try:
        r = requests.post(
            email_sending_endpoint,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"}
        )
        return True
    except Exception:
        print("❎Exception occured while calling the endpoint")
        return False
#==================END VALIDATION===================

# ====== CONFIG ======
WAIT_PER_PHOTO = (1.5, 2.8)           # stay time on photo
WAIT_SCROLL = (0.8, 1.4)              # pause between scrolls
WAIT_BETWEEN_PAGES = (6, 10)          # pause after each group page
SCROLL_DISTANCE_RANGE = (750, 850)    # per small scroll
PHOTOS_TARGET = 400                   # aim to view ~400 photos per group
MAX_SCROLL_ATTEMPTS_FACTOR = 4        # attempt multiplier
IDLE_EVERY = 25                       # after every 25 photos, idle for few seconds
IDLE_DURATION = (4, 8)                # idle time range
already_opened_profiles = {}          # profile_id -> open_result
MAX_RETRIES = 3                       # max retries to open profile
stagnant_attempts = 0
MAX_STAGNANT_ATTEMPTS = 5  # e.g., after 5 stagnant checks, stop

# ====================
import random
import time

def simulate_human_scroll(driver, total_scroll=300):

    try:
        steps = random.randint(3,6)
        remaining = total_scroll

        for i in range(steps):
            if i == steps - 1:
                delta_y = remaining
            else:
                part = total_scroll / steps
                delta_y = random.uniform(0.6, 1.4) * part
                remaining -= delta_y

            driver.execute_script("""
                const deltaY = arguments[0];
                const elements = document.querySelectorAll('*');
                const randomEl = elements[Math.floor(Math.random() * elements.length)];
                
                // Dispatch a fake wheel event for realism
                const evt = new WheelEvent('wheel', {
                    deltaY: deltaY,
                    bubbles: true,
                    cancelable: true
                });
                if (randomEl) randomEl.dispatchEvent(evt);

                // Actually scroll the window (or body) for visible movement
                window.scrollBy({ top: deltaY, behavior: 'auto' });
            """, delta_y)

            # Small random pause for human-like pacing
            time.sleep(random.uniform(0.05, 0.25))

    except Exception as e:
        print("Human scroll simulation failed")

def handle_login_issues(driver , profile):
    
    driver.get("https://www.facebook.com")
    time.sleep(3)
    
    if "checkpoint" in driver.current_url:
        print(f"[{profile['name']}] ⛔⛔⛔⛔⛔⛔ Detected checkpoint page.")
    
    driver.execute_script("""
                    const loginBtn = document.querySelector('button[name="login"]');
                    if (loginBtn) loginBtn.click();
                """)
    
    time.sleep(random.uniform(1.8,3.8))
    
    driver.execute_script("""
        const continueBtn = Array.from(document.querySelectorAll('span'))
            .find(el => el.textContent.trim().toLowerCase() === 'continue');
        if (continueBtn) continueBtn.click();
    """)
    
    #recaptcha detection       
    recaptcha = False
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "recaptcha-checkbox-border"))
        )
        recaptcha = True
    except:
        print()
        
    if recaptcha:
        for i in range(2):
            driver.back()
            driver.get("https://www.facebook.com")
            time.sleep(random.randint(3,5))
            
    # okay button for remember password
    driver.execute_script("""
        const okButton = Array.from(document.querySelectorAll('[role="button"]'))
            .find(el => el.getAttribute('aria-label')?.toLowerCase() === 'ok');
        if (okButton) okButton.click();
    """)
    time.sleep(random.randint(2,3))
    
    
    #dismiss button 
    driver.execute_script("""
        const dismissBtn = Array.from(document.querySelectorAll('[role="button"]'))
            .find(el => el.getAttribute('aria-label')?.toLowerCase() === 'dismiss');
        if (dismissBtn) dismissBtn.click();
    """)
    
    time.sleep(random.uniform(1.5,2.5))

    return
def run_story_viewer(profile, links, num_loops, index, profiles, window_manager, photos_to_scroll=random.randint(300, 400), reuse=False):
    client = IXBrowserClient()
    profile_id = profile['profile_id']

    # Open profile if not reused
    if not reuse or str(profile_id) not in already_opened_profiles:
        for attempt in range(MAX_RETRIES):
            open_result = client.open_profile(profile_id=profile_id, load_extensions=False, disable_extension_welcome_page=False)
            if open_result:
                already_opened_profiles[str(profile_id)] = open_result
                break
            time.sleep(3 + attempt * 2)
        else:
            print(f"⛔ [{profile_id}] Skipping profile after {MAX_RETRIES} failed attempts.")
            return

    open_result = already_opened_profiles[str(profile_id)]
    webdriver_path = open_result['webdriver']
    debugger_address = open_result['debugging_address']

    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("debuggerAddress", debugger_address)
    driver = Chrome(service=Service(webdriver_path), options=options)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            """
        },
    )
    #client.arrange_tile_opened_profile(adaptive=1)
    
    # # Set initial minimized size
    min_width = 270
    min_height = 180

    # Grid layout logic (5 per row, 4 rows max)
    columns = 5
    x = (index % columns) * min_width
    y = (index // columns) * min_height

    # Apply window size and position
    driver.set_window_size(min_width, min_height)
    driver.set_window_position(x, y)
    
    # Add this window to the rotation manager
    window_manager.add_window(profile_id, driver, (x, y))

    print(f"✅ Profile {profile['name']} launched.")
    handle_login_issues(driver=driver, profile=profile)

    try:
        for loop in range(num_loops):
            if (loop + 1) % 10 == 0:
                handle_login_issues(driver=driver, profile=profile)

            for group_url in links:
                driver.get(group_url)
                time.sleep(random.uniform(3, 5))

                # Check login status
                is_logged_out = driver.execute_script("""
                    return Array.from(document.querySelectorAll('span'))
                        .some(el => el.textContent.trim().toLowerCase() === 'log in');
                """)
                if is_logged_out:
                    print(f"[{profile['name']}] ⛔ Logged out. Please login manually within 10 minutes.")
                    time.sleep(600)
                    continue

                print(f"[{profile['name']}] 🧭 Starting natural scroll in group to see photos...")

                seen_photos = set()
                last_scroll_height = 0

                while len(seen_photos) < int(photos_to_scroll) :

                    scroll_distance = random.randint(*SCROLL_DISTANCE_RANGE)
                    simulate_human_scroll(driver, scroll_distance)
                    time.sleep(random.uniform(*WAIT_SCROLL))
                    simulate_human_scroll(driver)
                    time.sleep(random.uniform(*WAIT_SCROLL))

                    # Allow lazy-loaded images to appear
                    time.sleep(random.uniform(0.5, 1.0))

                    # Collect visible images
                    new_imgs = driver.execute_script("""
                        return Array.from(document.querySelectorAll('img'))
                            .filter(img => {
                                const rect = img.getBoundingClientRect();
                                const visible = rect.top < window.innerHeight && rect.bottom > 0;
                                const validSize = (img.naturalWidth || 0) >= 200 && (img.naturalHeight || 0) >= 200;
                                return visible && validSize && img.src && !img.src.startsWith('data:');
                            })
                            .map(img => img.src);
                    """)

                    # Simulate viewing new images
                    for src in new_imgs:
                        if src not in seen_photos:
                            seen_photos.add(src)
                            print(f"[{profile['name']}] 👁️ Viewing new image ({len(seen_photos)}/{photos_to_scroll})")

                            # Scroll image to center
                            try:
                                driver.execute_script("""
                                    (function(s){
                                        const img = Array.from(document.querySelectorAll('img')).find(i => i.src === s);
                                        if(!img) return false;
                                        const rect = img.getBoundingClientRect();
                                        const centerY = rect.top + rect.height/2 - window.innerHeight/2;
                                        window.scrollBy(0, centerY);
                                        return true;
                                    })(arguments[0]);
                                """, src)
                            except Exception:
                                pass

                            # Pause like a real viewer
                            time.sleep(random.uniform(*WAIT_PER_PHOTO))
                            simulate_human_scroll(driver)

                            # Small scroll nudge
                            driver.execute_script("window.scrollBy(0, Math.floor(window.innerHeight * 0.12));")

                            # Occasional idle pause
                            if len(seen_photos) % IDLE_EVERY == 0:
                                idle_time = random.uniform(*IDLE_DURATION)
                                print(f"[{profile['name']}] 💤 Taking short idle break ({idle_time:.1f}s)...")
                                time.sleep(idle_time)

                            if len(seen_photos) >= int(photos_to_scroll):
                                break

                    # Detect and handle stagnant scroll
                    current_scroll_height = driver.execute_script("return document.body.scrollHeight;")

                    if current_scroll_height == last_scroll_height:
                        time.sleep(random.uniform(3, 6))
                        simulate_human_scroll(driver, random.randint(300, 500))
                        #driver.execute_script("window.scrollBy(0, Math.floor(window.innerHeight * 0.2));")

                    last_scroll_height = current_scroll_height


                print(f"[{profile['name']}] ✅ Viewed ~{len(seen_photos)} photos. Refreshing page...")

                time.sleep(random.uniform(*WAIT_BETWEEN_PAGES))

            time.sleep(random.uniform(3, 6))
            driver.refresh()
            time.sleep(random.uniform(5, 8))

    except Exception as e:
        print(f"[{profile['name']}] ❌ Error: {e}")

    finally:
        # Remove from window manager before quitting
        window_manager.remove_window(profile_id)
        print(f"[{profile['name']}] ----> Done!")
        driver.quit()


def close_unused_profiles():
    client = IXBrowserClient()
    for key, value in already_opened_profiles.items():
        profile_id = value['profile_id']
        client.close_profile(profile_id)

def main(num_loops, page, limit,  max_workers , links, photos_to_scroll=300, reuse_open_profiles=False ):
    RUN_START_TIME = time.time()
    client = IXBrowserClient()
    profiles = client.get_profile_list(page=page, limit=limit)

    if not profiles:
        print("❌ No profiles found on the selected page.")
        return

    print(f"✅ Found {len(profiles)} profiles on page {page} (limit: {limit})")
    
    window_manager = WindowManager()

    max_threads = max_workers
    futures = []

    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        for idx, profile in enumerate(profiles):
            future = executor.submit(run_story_viewer, profile, links, num_loops, idx, profiles, window_manager, 
                                  photos_to_scroll=photos_to_scroll, reuse=reuse_open_profiles)
            futures.append(future)
            time.sleep(random.uniform(6, 8))

        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                print(f"❌ Thread execution failed: {e}")

    while True:
        
        log_run_summary(
        pages=links,                      # All story URLs worked on
        total_profiles=limit,             # Profiles fetched from IX Browser
        total_rounds=num_loops,           # From input
        start_time=RUN_START_TIME
    )


        try:
            # askyesno returns True/False, but we use it as "Run again?"
            from tkinter import filedialog, messagebox, Tk
            root = Tk()
            root.withdraw()  # hide the extra root window

            run_again = messagebox.askyesno("Batch completed", "Run again on same open profiles?\n\nYes = Run again (choose links file)\nNo  = Exit and close profiles")

            root.destroy()
        except Exception as e:
            # fallback to console if dialogs fail
            print("GUI dialogs unavailable, falling back to console input.")
            run_again = input("Enter 1 to run again, 2 to exit: ").strip() == "1"

        if run_again:
            # Open a file browser to pick the links file
            try:
                root = Tk()
                root.withdraw()
                links_path = filedialog.askopenfilename(title="Select links file", filetypes=[("Text Files","*.txt")])
                root.destroy()

                if not links_path:
                    print("❌ No file selected. Aborting re-run.")
                    close_unused_profiles()
                    break

                if not os.path.isfile(links_path):
                    print("❌ The file does not exist. Please check the path and try again.")
                    close_unused_profiles()
                    break

                with open(links_path, "r") as f:
                    links = [line.strip() for line in f if line.strip()]

                # Call main again, reusing open profiles
                main(num_loops, page, limit, max_workers, links, photos_to_scroll=photos_to_scroll, reuse_open_profiles=True)
            except Exception as e:
                print(f"❌ Failed to re-run with GUI file dialog: {e}")
                close_unused_profiles()
                break
        else:
            close_unused_profiles()
            break

# ---------------- UI WRAPPER ----------------
class RedirectLogger(object):
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, msg):
        color = "lime"  # default hacker green
        if "ERROR" in msg or "⛔" in msg or "❌" in msg:
            color = "red"
        elif "✅" in msg or "🟢" in msg:
            color = "lightgreen"
        elif "⚠️" in msg or "WARNING" in msg:
            color = "yellow"
        elif "🔄" in msg or "Working" in msg:
            color = "cyan"

        self.text_widget.after(1, self._write, msg, color)


    def _write(self, msg, color):
        self.text_widget.insert(tk.END, msg, color)
        self.text_widget.tag_config(color, foreground=color)
        self.text_widget.see(tk.END)

    def flush(self): pass


import tkinter.font as tkFont

class BotUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Facebook Groups Tool - support: tyb3122@gmail.com")

        # Modern dark-navy theme (colors only)
        self.root.configure(bg="#0b1220")
        style_fg = "#d7e9f4"       # soft off-white for labels/text
        style_bg = "#071017"       # deep charcoal for log background
        entry_bg = "#0f1720"       # panel background for entries
        button_bg = "#0ea5a4"      # teal accent for buttons

        # Top header (beautiful, compact)
        header_frame = tk.Frame(self.root, bg="#071017", pady=8)
        header_frame.pack(fill=tk.X)
        hdr_font = tkFont.Font(family="Segoe UI", size=14, weight="bold")
        sub_font = tkFont.Font(family="Segoe UI", size=9)
        tk.Label(header_frame, text="Facebook Groups Tool", bg="#071017", fg="#bfeee6", font=hdr_font).pack(side=tk.LEFT, padx=12)
        # right-side contact button
        contact_btn = tk.Button(header_frame, text="Contact", bg="#0ea5a4", fg="#042022", font=sub_font, relief=tk.FLAT, padx=8, pady=2, cursor="hand2")
        contact_btn.pack(side=tk.RIGHT, padx=8)
        contact_btn.bind("<Button-1>", lambda e: self.show_contact())
        tk.Label(header_frame, text="support: tyb3122@gmail.com", bg="#071017", fg="#9fded3", font=sub_font).pack(side=tk.RIGHT, padx=6)

        # Left frame
        left = tk.Frame(self.root, padx=10, pady=10, bg="#0f1720")
        left.pack(side=tk.LEFT, fill=tk.Y)

        self.entries = {}
        for label, default in [
            ("🔑 User Email",""),
            ("Rounds (num_loops)","1"),
            ("Profiles per Page (limit)","2"),
            ("Page Number","1"),
            ("Workers","2"),
            ("Photos to Scroll","350")
        ]:
            tk.Label(left, text=label, fg=style_fg, bg="#0f1720").pack(anchor="w")
            e = tk.Entry(left, width=20, bg=entry_bg, fg=style_fg, insertbackground=style_fg)
            e.insert(0, default)
            e.pack(anchor="w", pady=2)
            self.entries[label] = e

        tk.Label(left, text="Links File Path", fg=style_fg, bg="#0b1220").pack(anchor="w")
        self.links_path = tk.Entry(left, width=20, bg=entry_bg, fg=style_fg, insertbackground=style_fg)
        self.links_path.pack(anchor="w", pady=2)
        tk.Button(left, text="Browse", command=self.browse_file, bg=button_bg, fg=style_fg).pack(anchor="w")

        self.status_label = tk.Label(left, text="⚪ Idle", fg="grey", bg="#0b1220")
        self.status_label.pack(pady=10)

        tk.Button(left, text="▶ Run Bot", command=self.run_bot, bg=button_bg, fg="#042022").pack(pady=5)
        tk.Button(left, text="❌ Exit", command=self.safe_exit, bg="#0b1220", fg=style_fg).pack()

        # Right frame
        right = tk.Frame(self.root, padx=10, pady=10, bg="#071017")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(right, text="📜 Logs", fg=style_fg, bg="#071017").pack(anchor="w")
        self.log_box = scrolledtext.ScrolledText(
            right, wrap=tk.WORD, height=25, width=80,
            bg=style_bg, fg=style_fg, insertbackground=style_fg
        )
        # Slightly different tint for log text
        self.log_box.config(bg=style_bg, fg="#bfeee6", font=("Consolas", 11, "bold"))
        self.log_box.pack(fill=tk.BOTH, expand=True)
        # (Removed old printed header from logs — header is now in the top bar)

        # Lock header, then re-enable for logs
        self.log_box.config(state=tk.DISABLED)
        self.log_box.config(state=tk.NORMAL)

        # Redirect stdout & stderr
        sys.stdout = RedirectLogger(self.log_box)
        sys.stderr = RedirectLogger(self.log_box)

        # Catch window close
        self.root.protocol("WM_DELETE_WINDOW", self.safe_exit)


    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text Files","*.txt")])
        if file_path:
            self.links_path.delete(0, tk.END)
            self.links_path.insert(0, file_path)

    def show_contact(self):
        # modal contact dialog themed to the app
        win = tk.Toplevel(self.root)
        win.title("Contact Developer")
        win.configure(bg="#071017")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text="Contact Developer", bg="#071017", fg="#bfeee6", font=("Segoe UI", 12, "bold")).pack(pady=(10,6), padx=12)
        info = (
            "Name: Muhammad Tayyab\n"
            "Email: tyb3122@gmail.com\n"
            "WhatsApp: +92-301-8761445\n"
        )
        tk.Label(win, text=info, bg="#071017", fg="#d7e9f4", font=("Segoe UI", 10), justify="left").pack(padx=16)
        tk.Button(win, text="Close", command=lambda: (win.grab_release(), win.destroy()), bg="#0ea5a4", fg="#042022", padx=10, pady=6).pack(pady=(10,12))

        # center the dialog over the main window
        self.root.update_idletasks()
        w = 360
        h = 140
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (w // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (h // 2)
        try:
            win.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            pass

    def gui_authenticate(self, email_input):
        """
        Run GUI prompts on the main thread and return True/False.
        Since run_bot's target runs on a worker thread, we schedule the GUI action
        on the main thread with root.after and wait using threading.Event().
        """
        done = threading.Event()
        result = {"ok": False}

        def ask():
            # check allowed emails
            if not validate_email(email_input):
                messagebox.showerror("Unauthorized", "This email is not authorized to run the bot.")
                result["ok"] = False
                done.set()
                return

            # generate & send code
            code = generate_code()
            sent = send_code(email_input, code)
            if not sent:
                messagebox.showerror("Email Failed", "Failed to send verification email. Please try again later.")
                result["ok"] = False
                done.set()
                return

            # ask the user to enter the code via a simple dialog
            prompt = f"A verification code was sent to {email_input}.\nPlease enter the code to continue."
            entered = simpledialog.askstring("Enter verification code", prompt, parent=self.root)

            if entered is None:
                # user cancelled
                result["ok"] = False
            elif str(entered).strip() == str(code):
                messagebox.showinfo("Verified", "✅ Authentication successful.")
                result["ok"] = True
            else:
                messagebox.showerror("Wrong code", "❌ The code you entered is incorrect.")
                result["ok"] = False

            done.set()

        # schedule dialog on UI thread
        self.root.after(0, ask)
        # wait until the user responds
        done.wait()
        return result["ok"]

    def run_bot(self):
        self.status_label.config(text="🟢 Running...", fg="green")

        def target():
            try:
                user_email = self.entries["🔑 User Email"].get().strip()
                if not user_email:
                    # show dialog on main thread (safe to call from worker here via after)
                    def warn():
                        messagebox.showwarning("Email Required", "Please enter an email before running the bot.")
                    self.root.after(0, warn)
                    return

                print("🔄 Validating email...")

                # Use GUI-based authentication (this will prompt user for code)
                ok = self.gui_authenticate(user_email)
                if not ok:
                    # auth failed; show error then stop
                    def show_err():
                        messagebox.showerror("Email Error", "⛔ Invalid or expired email code. Access denied.")
                    self.root.after(0, show_err)
                    self.status_label.config(text="⚪ Idle", fg="grey")
                    return

                # If valid
                def info_ok():
                    messagebox.showinfo("License Validated", "✅ License validated successfully!")
                self.root.after(0, info_ok)
                print("✅ License validated. Starting bot...")

                num_loops = int(self.entries["Rounds (num_loops)"].get())
                limit = int(self.entries["Profiles per Page (limit)"].get())
                page = int(self.entries["Page Number"].get())
                workers = int(self.entries["Workers"].get())
                photos_to_scroll = self.entries["Photos to Scroll"].get().strip()
                links_file = self.links_path.get().strip()

                if not os.path.isfile(links_file):
                    raise FileNotFoundError("Links file does not exist")

                links = []
                try:
                    with open(links_file, "r", encoding="utf-8") as f:
                        links = [line.strip() for line in f if line.strip()]
                except UnicodeDecodeError:
                    # Fallback: try Windows default encoding
                    with open(links_file, "r", encoding="latin-1") as f:
                        links = [line.strip() for line in f if line.strip()]

                print(f"✅ Loaded {len(links)} links from file.")
                print(*links, sep="\n")

                main(num_loops, page, limit, workers, links, photos_to_scroll=photos_to_scroll)

            except Exception as e:
                err = "".join(traceback.format_exception(type(e), e, e.__traceback__))
                print(f"{Fore.RED}⛔ ERROR OCCURRED:\n{err}{Style.RESET_ALL}")
                # show error on UI thread
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            finally:
                self.status_label.config(text="⚪ Idle", fg="grey")

        threading.Thread(target=target, daemon=True).start()

    def safe_exit(self):
        try:
            print("🛑 Closing application safely...")
            close_unused_profiles()
        except Exception:
            pass
        self.root.destroy()
        os._exit(0)



if __name__ == "__main__":
    multiprocessing.freeze_support()
    root = tk.Tk()
    app = BotUI(root)
    root.mainloop()