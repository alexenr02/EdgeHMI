#!/usr/bin/env python3
"""
EdgeHMI build script - automates CMake build, test, clean, and install.
Always builds with 8 parallel jobs for fast compilation.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# Project root directory (where this script lives)
PROJECT_ROOT = Path(__file__).parent.resolve()
BUILD_DIR = PROJECT_ROOT / "build"
PARALLEL_JOBS = 8


def print_header(message):
    """Print a section header for clarity."""
    print(f"\n{'=' * 60}")
    print(f"  {message}")
    print(f"{'=' * 60}\n")


def run_command(cmd, cwd=None, check=True):
    """Run a shell command and handle errors."""
    if cwd is None:
        cwd = PROJECT_ROOT
    
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd, check=check)
    return result.returncode == 0


def clean():
    """Remove the build directory."""
    print_header("Cleaning build directory")
    
    if BUILD_DIR.exists():
        print(f"Removing {BUILD_DIR}")
        shutil.rmtree(BUILD_DIR)
        print("Clean complete.")
    else:
        print("Build directory does not exist. Nothing to clean.")
    
    return True


def configure():
    """Run CMake configuration."""
    print_header("Configuring with CMake")
    
    # Create build directory if it doesn't exist
    BUILD_DIR.mkdir(exist_ok=True)
    
    # Run CMake configuration
    return run_command(["cmake", ".."], cwd=BUILD_DIR)


def build():
    """Build the project with parallel jobs."""
    print_header(f"Building with {PARALLEL_JOBS} parallel jobs")
    
    # Ensure build directory exists and is configured
    if not (BUILD_DIR / "CMakeCache.txt").exists():
        if not configure():
            return False
    
    # Build with parallel jobs
    return run_command(
        ["cmake", "--build", ".", "-j", str(PARALLEL_JOBS)],
        cwd=BUILD_DIR
    )


def test():
    """Run CTest suite."""
    print_header("Running tests")
    
    # Ensure project is built
    if not (BUILD_DIR / "bin").exists():
        print("Build directory not found. Building first...")
        if not build():
            return False
    
    # Run tests with verbose output on failure
    return run_command(
        ["ctest", "--output-on-failure"],
        cwd=BUILD_DIR
    )


def install():
    """Install the project (requires sudo for system paths)."""
    print_header("Installing")
    
    # Ensure project is built
    if not (BUILD_DIR / "bin").exists():
        print("Build directory not found. Building first...")
        if not build():
            return False
    
    print("\nNote: Installation may require sudo for system paths.")
    print("Default install prefix: /usr/local")
    print("To change prefix, reconfigure with: cmake .. -DCMAKE_INSTALL_PREFIX=/path")
    
    proceed = input("\nProceed with installation? [y/N]: ").strip().lower()
    if proceed != 'y':
        print("Installation cancelled.")
        return True
    
    # Check if we need sudo
    install_prefix = "/usr/local"  # Default
    cache_file = BUILD_DIR / "CMakeCache.txt"
    if cache_file.exists():
        with open(cache_file, 'r') as f:
            for line in f:
                if line.startswith("CMAKE_INSTALL_PREFIX:PATH="):
                    install_prefix = line.split("=", 1)[1].strip()
                    break
    
    # Use sudo if installing to system path
    needs_sudo = install_prefix.startswith("/usr") or install_prefix.startswith("/opt")
    cmd = ["cmake", "--install", "."]
    
    if needs_sudo:
        print(f"Installing to {install_prefix} (requires sudo)")
        cmd = ["sudo"] + cmd
    
    return run_command(cmd, cwd=BUILD_DIR)


def clean_build():
    """Clean and build from scratch."""
    if not clean():
        return False
    return build()


def show_menu():
    """Display interactive menu."""
    while True:
        print("\n" + "=" * 60)
        print("  EdgeHMI Build Script")
        print("=" * 60)
        print("\n  1. Clean & Build")
        print("  2. Build only")
        print("  3. Test")
        print("  4. Clean only")
        print("  5. Install")
        print("  6. Full workflow (clean, build, test)")
        print("  0. Exit")
        print("\n" + "=" * 60)
        
        choice = input("\nSelect option [0-6]: ").strip()
        
        if choice == "1":
            clean_build()
        elif choice == "2":
            build()
        elif choice == "3":
            test()
        elif choice == "4":
            clean()
        elif choice == "5":
            install()
        elif choice == "6":
            if clean_build():
                test()
        elif choice == "0":
            print("\nExiting. Goodbye!")
            break
        else:
            print("\nInvalid choice. Please try again.")


def show_help():
    """Display help information."""
    help_text = """
EdgeHMI Build Script - Usage Guide

USAGE:
    python build.py [COMMAND]

COMMANDS:
    clean           Remove build directory
    build           Build project (runs configure if needed)
    test            Run CTest suite
    install         Install binaries and services (may need sudo)
    clean-build     Clean and build from scratch
    full            Clean, build, and test
    menu            Show interactive menu (default if no command)
    help            Show this help message

FEATURES:
    - Always builds with 8 parallel jobs (-j8) for speed
    - Automatically configures with CMake if needed
    - Clean error handling and status messages
    - Interactive menu for easy use

EXAMPLES:
    python build.py               # Show interactive menu
    python build.py build         # Just build
    python build.py clean-build   # Clean and build
    python build.py full          # Clean, build, and test
    python build.py test          # Run tests
    python build.py install       # Install (prompts for confirmation)

BUILD OUTPUT:
    Binaries:       build/bin/edgehmi-app
                    build/bin/sensor-service
    Systemd unit:   build/sensor-service/sensor-service.service

NOTES:
    - Build directory: {build_dir}
    - Parallel jobs: {jobs}
    - Install prefix: /usr/local (change with CMAKE_INSTALL_PREFIX)
    - Use 'sudo python build.py install' if install prefix requires root

For more information, see README.md
""".format(build_dir=BUILD_DIR, jobs=PARALLEL_JOBS)
    
    print(help_text)


def main():
    """Main entry point - parse arguments or show menu."""
    # Check if we're in the project root
    if not (PROJECT_ROOT / "CMakeLists.txt").exists():
        print("Error: CMakeLists.txt not found. Run this script from the project root.")
        sys.exit(1)
    
    # Parse command-line arguments
    if len(sys.argv) < 2:
        # No arguments - show interactive menu
        show_menu()
    else:
        command = sys.argv[1].lower()
        
        success = True
        
        if command == "clean":
            success = clean()
        elif command == "build":
            success = build()
        elif command == "test":
            success = test()
        elif command == "install":
            success = install()
        elif command == "clean-build":
            success = clean_build()
        elif command == "full":
            success = clean_build() and test()
        elif command == "menu":
            show_menu()
        elif command in ["help", "-h", "--help"]:
            show_help()
        else:
            print(f"Error: Unknown command '{command}'")
            print("Run 'python build.py help' for usage information.")
            sys.exit(1)
        
        # Exit with appropriate code
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
