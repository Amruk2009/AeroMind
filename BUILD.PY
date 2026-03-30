"""
AeroMind — PyInstaller Build Script
Works on any PC regardless of where the project is cloned.
Edit ONLY the model filename if you use a different model.
"""

import PyInstaller.__main__
import os
import shutil
import sys


# ============================================================
# ONLY EDIT THIS if your model filename is different
MODEL_FILENAME = "mistral-7b-instruct-v0.3-q4_k_m.gguf"
# ============================================================


def get_base_dir():
    """Always returns the folder this build.py is sitting in"""
    return os.path.dirname(os.path.abspath(__file__))


def build():
    base_dir = get_base_dir()
    src_dir  = os.path.join(base_dir, "src")
    dist_dir = os.path.join(base_dir, "dist")
    build_dir = os.path.join(base_dir, "build")

    # Check src exists
    if not os.path.exists(src_dir):
        print(f"ERROR: src/ folder not found at {src_dir}")
        sys.exit(1)

    # Clean old builds
    print("Cleaning old builds...")
    for folder in [dist_dir, build_dir]:
        if os.path.exists(folder):
            shutil.rmtree(folder)

    # Find llama_cpp location for bundling
    try:
        import llama_cpp
        llama_cpp_dir = os.path.dirname(llama_cpp.__file__)
        print(f"Found llama_cpp at: {llama_cpp_dir}")
    except ImportError:
        print("ERROR: llama_cpp not installed. Run: pip install llama-cpp-python --prefer-binary")
        sys.exit(1)

    add_data = [
        f"{src_dir}{os.sep}gui{os.pathsep}gui",
        f"{src_dir}{os.sep}engine{os.pathsep}engine",
        f"{llama_cpp_dir}{os.pathsep}llama_cpp",
    ]

    add_binary = []
    lib_path = os.path.join(llama_cpp_dir, "lib")
    if os.path.exists(lib_path):
        for dll in os.listdir(lib_path):
            if dll.endswith(".dll"):
                add_binary.append(
                    f"{os.path.join(lib_path, dll)}{os.pathsep}llama_cpp{os.sep}lib"
                )

    hidden_imports = [
        "llama_cpp",
        "llama_cpp.llama_cpp",
        "PIL",
        "PIL.Image",
        "PIL.ImageTk",
    ]

    entry_point = os.path.join(src_dir, "gui", "main_window.py")

    args = [
        entry_point,
        "--name=AeroMind",
        "--onefile",
        "--windowed",
        "--icon=NONE",
        f"--distpath={dist_dir}",
        f"--workpath={build_dir}",
        f"--specpath={base_dir}",
        "--clean",
        "--noconfirm",
    ]

    for data in add_data:
        args.append(f"--add-data={data}")
    for binary in add_binary:
        args.append(f"--add-binary={binary}")
    for imp in hidden_imports:
        args.append(f"--hidden-import={imp}")

    print("Building AeroMind.exe...")
    PyInstaller.__main__.run(args)

    print("\n" + "="*50)
    print("Build complete!")
    print(f"Output: {dist_dir}\\AeroMind.exe")
    print()
    print("Next steps:")
    print(f"  1. Create folder:  {dist_dir}\\models\\")
    print(f"  2. Copy your model ({MODEL_FILENAME}) into that folder")
    print(f"  3. Double-click AeroMind.exe to launch")
    print("="*50)


def setup_usb_structure():
    base_dir = get_base_dir()
    usb_dir  = os.path.join(base_dir, "USB_RELEASE")
    dist_dir = os.path.join(base_dir, "dist")

    print(f"\nSetting up USB structure in {usb_dir}...")

    os.makedirs(os.path.join(usb_dir, "models"), exist_ok=True)
    os.makedirs(os.path.join(usb_dir, "data"),   exist_ok=True)

    src_exe = os.path.join(dist_dir, "AeroMind.exe")
    dst_exe = os.path.join(usb_dir,  "AeroMind.exe")

    if os.path.exists(src_exe):
        shutil.copy2(src_exe, dst_exe)
        print("Copied AeroMind.exe")
    else:
        print("AeroMind.exe not found. Run 'python build.py' first.")
        return

    readme = f"""AEROMIND — USB Portable AI
==========================
1. Double-click AeroMind.exe to launch
2. First run: wait 30-60 seconds for model to load
3. No installation needed
4. No internet required
5. All data stays on this USB

Place your model file here:
  models\\{MODEL_FILENAME}

System Requirements:
  Windows 10/11 | 8GB RAM minimum | USB 3.0 recommended

Zero Trace Mode: Settings → Privacy → Ghost Mode
"""
    with open(os.path.join(usb_dir, "README.txt"), "w") as f:
        f.write(readme)

    print(f"\nUSB folder ready: {usb_dir}")
    print(f"Copy model to:    {usb_dir}\\models\\{MODEL_FILENAME}")
    print("Then copy the entire USB_RELEASE folder to your USB drive.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "usb":
        setup_usb_structure()
    else:
        build()
        print("\nTip: Run 'python build.py usb' to create USB-ready folder")