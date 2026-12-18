import PyInstaller.__main__
import customtkinter
import os
import sys
import subprocess
import shutil

# Get customtkinter path for adding data
ctk_path = os.path.dirname(customtkinter.__file__)

# Define separator based on OS
sep = ';' if sys.platform == 'win32' else ':'

# Version info
version = "v1.8.1"
app_name = f"SiteScraper_Boomcycle_{version}"
exe_name = f"{app_name}.exe"

# Build command args
args = [
    'scraper_gui.py',
    f'--name={app_name}',
    '--onefile',
    '--windowed',
    '--noconfirm',
    '--icon=scraper_icon.ico',
    f'--add-data={ctk_path}{sep}customtkinter',
    f'--add-data=sitemap_scraper.py{sep}.',
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=sitemap_scraper',
]

print(f"Building {app_name} with args: {args}")
PyInstaller.__main__.run(args)

# --- Deployment Step (Shortcut) ---
desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
workspace_dir = os.getcwd()
target_exe = os.path.join(workspace_dir, "dist", exe_name)
shortcut_path = os.path.join(desktop_path, f"{app_name}.lnk")

print(f"\n--- Starting Shortcut Deployment ---")
print(f"Target: {target_exe}")
print(f"Shortcut Path: {shortcut_path}")

def create_windows_shortcut(target, shortcut_path, working_dir):
    """Create a Windows .lnk shortcut using PowerShell"""
    powershell_command = (
        f"$s = (New-Object -COM WScript.Shell).CreateShortcut('{shortcut_path}'); "
        f"$s.TargetPath = '{target}'; "
        f"$s.WorkingDirectory = '{working_dir}'; "
        f"$s.Save()"
    )
    try:
        subprocess.run(["powershell", "-Command", powershell_command], check=True)
        return True
    except Exception as e:
        print(f"❌ Failed to create shortcut via PowerShell: {e}")
        return False

# Cleanup previous version EXE if it exists on desktop (to avoid confusion)
old_exe_on_desktop = os.path.join(desktop_path, "SiteScraper_Boomcycle_v1.7.6.exe")
if os.path.exists(old_exe_on_desktop):
    try:
        os.remove(old_exe_on_desktop)
        print(f"🧹 Removed old v1.7.6 EXE from desktop.")
    except Exception as e:
        print(f"⚠️ Could not remove old v1.7.6 EXE: {e}")

# Cleanup even the v1.7.7 EXE if it was copied there previously
new_exe_on_desktop = os.path.join(desktop_path, exe_name)
if os.path.exists(new_exe_on_desktop):
    try:
        os.remove(new_exe_on_desktop)
        print(f"🧹 Removed previously copied v1.7.7 EXE from desktop.")
    except Exception as e:
        print(f"⚠️ Could not remove v1.7.7 EXE: {e}")

# Remove stale shortcuts so the desktop only presents the current build.
for old_version in ("v1.7.6", "v1.7.7", "v1.8.0"):
    old_shortcut = os.path.join(desktop_path, f"SiteScraper_Boomcycle_{old_version}.lnk")
    if os.path.exists(old_shortcut):
        try:
            os.remove(old_shortcut)
            print(f"Removed old {old_version} desktop shortcut.")
        except Exception as e:
            print(f"Could not remove old {old_version} shortcut: {e}")

if os.path.exists(target_exe):
    if create_windows_shortcut(target_exe, shortcut_path, workspace_dir):
        print(f"✅ Successfully created shortcut '{app_name}.lnk' on Desktop!")
    else:
        print(f"❌ Failed to create desktop shortcut.")
else:
    print(f"❌ Error: Compiled executable not found at {target_exe}")
