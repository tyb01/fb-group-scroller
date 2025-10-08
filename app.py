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
import webbrowser
from tkinter import ttk
import smtplib, random, string
import webbrowser
from email.mime.text import MIMEText
from tkinter import filedialog, messagebox, scrolledtext, simpledialog
from ixbrowser_local_api import IXBrowserClient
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

# Initialize colorama
init(autoreset=True)
# ---------------- BOT CODE ----------------

# Deployment Information
deployment_id = "AKfycbz-8hE1XbF4oFfLYAt7sfwAsxz0mMc8TUP6e7zVV8HGVN2so3leoC0Thc5Cz_UqxDjH"
app_url = "https://script.google.com/macros/s/AKfycbz-8hE1XbF4oFfLYAt7sfwAsxz0mMc8TUP6e7zVV8HGVN2so3leoC0Thc5Cz_UqxDjH/exec"
summary_app_url= "https://script.google.com/macros/s/AKfycbwXQPV4-V3t3tcuyy22OMKP-LHAkLYvzj0sl6mKMXc0ltu1aneMtb-zufpL20Z0CTE-Ug/exec"
secrets_deployment_id = "AKfycbzm1Z10Xs8XNxurvFW_qLR3-vG4at2wmi4Ot6lVnM8pmu2tsfEW2JxXj2gZBlDsmVXj4A"
secrets_app_url = "https://script.google.com/macros/s/AKfycbzm1Z10Xs8XNxurvFW_qLR3-vG4at2wmi4Ot6lVnM8pmu2tsfEW2JxXj2gZBlDsmVXj4A/exec"


client              = IXBrowserClient()
fingerprint_config = {
    "language_type"  : 2,
    "language"       :"us"
}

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
    email_sending_endpoint = get_env_variable("email_sending_endpoint")
except Exception as e:
    print(f"Error while accessing secrets: {e}")
    email_sending_endpoint = None

def validate_email(email):
    url = app_url
    try:
        response = requests.get(url)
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

WAIT_PER_PHOTO = (2, 3)
WAIT_BETWEEN_PAGES = (5, 8)
MAX_RETRIES = 3
already_opened_profiles = {}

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

def run_group_worker(profile, links, num_loops, index,  photos_to_scroll= random.randint(300,400), reuse=False):
    profile_id = profile['profile_id']

    # Open profile if not already open or reuse not requested
    if not reuse or str(profile_id) not in already_opened_profiles:
        for attempt in range(MAX_RETRIES):
            open_result = client.open_profile_with_random_fingerprint(profile_id = profile_id, fingerprint_config=fingerprint_config)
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
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"}
    )

    # Position window in a grid (minimal visibility)
    client.arrange_tile_opened_profile(adaptive=1)

    print(f"✅ Profile {profile['name']} launched.")
    handle_login_issues(driver=driver, profile=profile)

    try:
        for loop in range(num_loops):
            if (loop + 1) % 10 == 0:
                handle_login_issues(driver=driver, profile=profile)

            for group_url in links:
                print(f"💻 [{profile['name']}] Loop {loop + 1} visiting group: {group_url}")
                driver.get(group_url)
                time.sleep(random.uniform(3, 5))

                # Check login status
                is_logged_out = driver.execute_script("""
                            Array.from(document.querySelectorAll('span')).some(function(el) {
                            return el.textContent.trim().toLowerCase() === 'log in';
                        });

                """)
                if is_logged_out:
                    print(f"[{profile['name']}] ⛔ Logged out. Please login manually within 10 minutes.")
                    time.sleep(600)
                    continue

                print(f"[{profile['name']}] 🧭 Starting natural scroll in group to see photos...")

                seen_photos = set()
                scroll_attempts = 0
                last_scroll_height = 0

                while len(seen_photos) < photos_to_scroll and scroll_attempts < photos_to_scroll * 4:
                    scroll_attempts += 1

                    # Scroll small random distances for natural movement
                    scroll_distance = random.randint(300, 800)
                    driver.execute_script(f"window.scrollBy(0, {scroll_distance});")
                    time.sleep(random.uniform(0.8, 2.0))

                    # Collect visible images
                    new_imgs = driver.execute_script("""
                                                     Array.from(document.querySelectorAll('img'))
                                                    .filter(img => {
                                                        const rect = img.getBoundingClientRect();
                                                        const visible = rect.top < window.innerHeight && rect.bottom > 0;
                                                        const validSize = (img.naturalWidth || 0) >= 200 && (img.naturalHeight || 0) >= 200;
                                                        return visible && validSize && img.src && !img.src.startsWith('data:');
                                                    })
                                                    .map(img => img.src);
                                                                        """)

                    # Simulate pausing when "seeing" a new image
                    for src in new_imgs:
                        if src not in seen_photos:
                            seen_photos.add(src)
                            print(f"[{profile['name']}] 👁️ Viewing new image ({len(seen_photos)}/{photos_to_scroll})")

                            # Try to scroll the specific image into center view, then pause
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

                            # Stay on the photo for ~2-3 seconds (natural viewing)
                            time.sleep(*WAIT_PER_PHOTO)
                            
                            # Small nudge after viewing to advance
                            try:
                                driver.execute_script("window.scrollBy(0, Math.max(40, Math.floor(window.innerHeight*0.12)));")
                            except Exception:
                                pass

                            if len(seen_photos) >= photos_to_scroll:
                                break

                    # Detect bottom or stagnation
                    current_scroll_height = driver.execute_script("return document.body.scrollHeight;")
                    if current_scroll_height == last_scroll_height:
                        print(f"[{profile['name']}] ⚠️ Reached end or stagnant page.")
                        break
                    last_scroll_height = current_scroll_height

                print(f"[{profile['name']}] ✅ Viewed ~{len(seen_photos)} photos. Refreshing page...")
                try:
                    driver.refresh()
                except Exception:
                    pass
                time.sleep(random.uniform(*WAIT_BETWEEN_PAGES))

            time.sleep(random.uniform(3, 6))

    except Exception as e:
        print(f"[{profile['name']}] ❌ Error: {e}")

    finally:
        print(f"[{profile['name']}] ----> Done!")
        driver.quit()

def close_unused_profiles():
    for key, value in already_opened_profiles.items():
        profile_id = value['profile_id']
        client.close_profile(profile_id)

def main(num_loops, page, limit,  max_workers , links, photos_to_scroll=random.randint(300,400), reuse_open_profiles=False ):
   
    RUN_START_TIME = time.time()
    profiles = client.get_profile_list(page=page, limit=limit)

    if not profiles:
        print("❌ No profiles found on the selected page.")
        return

    print(f"✅ Found {len(profiles)} profiles on page {page} (limit: {limit})")
    print(f"Launching profiles from page {page}...")

    max_threads = max_workers
    futures = []

    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        for idx, profile in enumerate(profiles):
            future = executor.submit(run_group_worker, profile, links, num_loops, idx, photos_to_scroll, reuse_open_profiles)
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
                main(num_loops, page, limit, max_workers, links, photos_to_scroll=photos_to_scroll,reuse_open_profiles=True)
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
        self.root.title("FB Group Scroller")
        try:
            self.root.geometry("860x600")
            self.root.minsize(760, 520)
        except Exception:
            pass

        self.root.configure(bg="#03110a")
        panel_bg = "#02140b"
        accent = "#01b704"
        label_fg = "#dfffe8"
        entry_bg = "#032017"

        # === Header ===
        header = tk.Frame(self.root, bg=panel_bg, height=36)
        header.pack(fill=tk.X)
        tk.Label(header, text="GROUP PHOTO SCROLLER", bg=panel_bg, fg=accent,
                 font=("Segoe UI", 12, "bold"), padx=8).pack(side=tk.LEFT, pady=6)
        contact_lbl = tk.Label(header, text="Contact", bg=panel_bg, fg=label_fg,
                               cursor="hand2", font=("Segoe UI", 9))
        contact_lbl.pack(side=tk.RIGHT, padx=8)
        contact_lbl.bind("<Button-1>", lambda e: self.show_contact())

        # === Scrollable main area ===
        main_container = tk.Frame(self.root, bg=panel_bg)
        main_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        canvas = tk.Canvas(main_container, bg=panel_bg, highlightthickness=0)
        scrollbar = tk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=panel_bg)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # === Split left/right ===
        main = tk.Frame(scrollable_frame, bg=panel_bg)
        main.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(main, bg=panel_bg)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 10), pady=6)

        self.entries = {}
        lbl_font = ("Segoe UI", 10, "bold")
        entry_font = ("Consolas", 11)

        fields = [
            ("🔑 User Email", ""),
            ("Rounds (num_loops)", "1"),
            ("Profiles per Page (limit)", "2"),
            ("Page Number", "1"),
            ("Workers", "2"),
            ("Photos to Scroll", "300"),
        ]
        for label, default in fields:
            tk.Label(left, text=label, fg=label_fg, bg=panel_bg, font=lbl_font)\
                .pack(anchor="w", pady=(6, 0))
            e = tk.Entry(left, width=28, bg=entry_bg, fg=label_fg,
                         insertbackground=label_fg, font=entry_font)
            e.insert(0, default)
            e.pack(anchor="w", pady=4)
            self.entries[label] = e

        # === Links file ===
        tk.Label(left, text="Links File", fg=label_fg, bg=panel_bg, font=lbl_font)\
            .pack(anchor="w", pady=(8, 0))
        self.links_path = tk.Entry(left, width=28, bg=entry_bg, fg=label_fg,
                                   insertbackground=label_fg, font=entry_font)
        self.links_path.pack(anchor="w", pady=4)
        browse_btn = tk.Button(left, text="Browse & Load", command=self.browse_file,
                               bg=accent, fg="#04200d")
        browse_btn.pack(anchor="w", pady=(0, 8))

        # === Links Preview ===
        tk.Label(left, text="Links Preview", fg=label_fg, bg=panel_bg, font=lbl_font)\
            .pack(anchor="w", pady=(6, 0))
        self.links_list = tk.Listbox(left, height=12, width=36,
                                     bg="#00120a", fg=label_fg)
        self.links_list.pack(anchor="w", pady=(4, 8))
        self.links_list.bind('<Double-1>', lambda e: self.open_selected_link())

        # === Buttons section (bottom) ===
        btn_frame = tk.Frame(left, bg=panel_bg)
        btn_frame.pack(anchor="center", pady=(8, 10))
        run_btn = tk.Button(btn_frame, text="▶ RUN", command=self.run_bot, bg=accent,
                            fg="#04200d", width=14, font=("Segoe UI", 10, "bold"))
        run_btn.pack(side=tk.LEFT, padx=8, pady=4)
        exit_btn = tk.Button(btn_frame, text="❌ EXIT", command=self.safe_exit,
                             bg="#229b00", fg="white", width=14,
                             font=("Segoe UI", 10, "bold"))
        exit_btn.pack(side=tk.LEFT, padx=8, pady=4)

        self.status_label = tk.Label(left, text="⚪ Idle", fg=label_fg, bg=panel_bg,
                                     font=("Segoe UI", 9))
        self.status_label.pack(anchor="w", pady=(6, 8))

        # === Logs ===
        right = tk.Frame(main, bg="#000000")
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=6)
        tk.Label(right, text="Live Logs", fg=label_fg, bg="#000000",
                 font=lbl_font).pack(anchor="w")
        self.log_box = scrolledtext.ScrolledText(
            right, wrap=tk.WORD, bg="#000000", fg="#b8fbe0",
            insertbackground="#b8fbe0", font=("Consolas", 11)
        )
        self.log_box.pack(fill=tk.BOTH, expand=True, padx=(0, 6), pady=(4, 0))
        self.log_box.insert(tk.END, "🔵 Developed by Muhammad Tayyab | FB Automation Tools\n\n")
        self.log_box.config(state=tk.DISABLED)

        # === Redirect console ===
        sys.stdout = RedirectLogger(self.log_box)
        sys.stderr = RedirectLogger(self.log_box)

        # === Scroll support for mouse wheel ===
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # === Safe exit ===
        self.root.protocol("WM_DELETE_WINDOW", self.safe_exit)


    def show_contact(self):
        # modal contact dialog centered over main window
        win = tk.Toplevel(self.root)
        win.title("Contact")
        win.configure(bg="#111011")
        win.resizable(False, False)

        # make modal
        win.transient(self.root)
        win.grab_set()

        # content
        tk.Label(win, text="Contact & Support", fg="#00ff33", bg="#111011", font=("Helvetica", 14, "bold")).pack(pady=(10,6))
        info = (
            "Developer: Muhammad Tayyab\n"
            "Email: tyb3122@email.com\n"
            "WhatsApp: +92-301-8761445\n"
            "Note: For license/support, include your system ID."
        )
        tk.Label(win, text=info, fg="#f7f3e8", bg="#111011", font=("Arial", 11), justify="left").pack(padx=12)
        tk.Button(win, text="Close", command=lambda: (win.grab_release(), win.destroy()), bg="#f7c948", fg="#222222", padx=10, pady=6).pack(pady=(8,10))

        # center the window over the parent
        self.root.update_idletasks()
        w = 420
        h = 170
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (w // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (h // 2)
        try:
            win.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            pass

    def open_selected_link(self):
        try:
            sel = self.links_list.curselection()
            if not sel:
                return
            url = self.links_list.get(sel[0])
            if url:
                webbrowser.open(url)
        except Exception:
            pass


    def browse_file(self):
        file_path = filedialog.askopenfilename(title="Select links file", filetypes=[("Text Files","*.txt"), ("All Files","*")])
        if not file_path:
            return
        try:
            self.links_path.delete(0, tk.END)
            self.links_path.insert(0, file_path)
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = [ln.strip() for ln in f.readlines() if ln.strip()]
            self.links_list.delete(0, tk.END)
            for ln in lines[:1000]:
                self.links_list.insert(tk.END, ln)
            try:
                self.log_box.config(state=tk.NORMAL)
                self.log_box.insert(tk.END, f"Loaded {len(lines)} links from: {os.path.basename(file_path)}\n")
                self.log_box.see(tk.END)
                self.log_box.config(state=tk.DISABLED)
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")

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
                photos_to_scroll = int(self.entries["Photos to Scroll"].get())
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

                photos_to_scroll = int(self.entries["Photos to Scroll"].get())

                main(num_loops, page, limit, workers, links, photos_to_scroll)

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