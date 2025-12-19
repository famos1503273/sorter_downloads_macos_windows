import os
import time
import shutil
import json
import platform

# ---------------- Config ----------------
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "..", "config.json")

def load_extensions():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [ext.lower() for ext in data.get("extensions", [])]

DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")

# ---------------- Gemeinsame Logik ----------------
def handle_file(path):
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    if ext not in load_extensions():
        return

    target_dir = os.path.join(DOWNLOADS, ext.upper())
    os.makedirs(target_dir, exist_ok=True)

    try:
        shutil.move(path, os.path.join(target_dir, os.path.basename(path)))
        print(f"✅ {os.path.basename(path)} → {ext.upper()}")
    except Exception as e:
        print(f"❌ Fehler bei {path}: {e}")

# ---------------- Polling für macOS / Linux ----------------
def run_polling():
    seen = set()
    while True:
        for f in os.listdir(DOWNLOADS):
            path = os.path.join(DOWNLOADS, f)
            if path in seen or not os.path.isfile(path):
                continue
            handle_file(path)
            seen.add(path)
        time.sleep(2)

# ---------------- Watchdog für Windows ----------------
def run_watchdog():
    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
    except ImportError:
        print("Watchdog nicht installiert, fall back auf Polling")
        run_polling()
        return

    class Handler(FileSystemEventHandler):
        def on_created(self, event):
            if not event.is_directory:
                handle_file(event.src_path)

    observer = Observer()
    observer.schedule(Handler(), DOWNLOADS, recursive=False)
    observer.start()
    print("📂 Downloads werden automatisch sortiert...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

# ---------------- Main ----------------
if __name__ == "__main__":
    OS = platform.system()
    if OS == "Windows":
        run_watchdog()
    else:
        run_polling()
