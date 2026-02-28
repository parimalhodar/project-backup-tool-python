import PyInstaller.__main__
import os
import shutil
import sys


def build_exe():
    """
    Builds the Project Backup Tool into a standalone .exe file.
    """

    # 1. Configuration
    app_name = "ProjectBackupTool"
    entry_point = "main.py"

    # Check if an icon exists (optional)
    icon_option = []
    if os.path.exists("icon.ico"):
        icon_option = [f'--icon=icon.ico']

    # 2. PyInstaller Arguments
    args = [
        entry_point,                  # Script to run
        f'--name={app_name}',         # Name of the .exe
        '--noconsole',                # Hide command prompt (GUI app)
        '--onefile',                  # Single executable
        '--clean',                    # Clean cache before building
        '--windowed',                 # Explicit windowed mode (Windows)

        # Reduce unnecessary size
        '--exclude-module=tkinter',
        '--exclude-module=matplotlib',
        '--exclude-module=numpy',
    ] + icon_option

    print(f"🔨 Starting build for {app_name}...")

    # 3. Run PyInstaller
    try:
        PyInstaller.__main__.run(args)
        print("\n✅ Build successful!")
        print(f"📂 Executable located at: {os.path.abspath('dist')}")
    except Exception as e:
        print(f"\n❌ Build failed: {e}")
        return  # Stop if build fails

    # 4. AUTO CLEANUP (No Enter Required)
    print("\n🧹 Removing temporary build files...")

    try:
        if os.path.exists("build"):
            shutil.rmtree("build")

        spec_file = f"{app_name}.spec"
        if os.path.exists(spec_file):
            os.remove(spec_file)

        print("✅ Cleanup complete.")
    except Exception as e:
        print(f"⚠️ Could not clean up: {e}")


if __name__ == "__main__":
    # Increase recursion limit for complex PySide projects
    sys.setrecursionlimit(5000)
    build_exe()
