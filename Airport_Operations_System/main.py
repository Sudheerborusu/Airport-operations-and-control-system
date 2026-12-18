# =============================================================================
# main.py — Entry Point for Airport Operations Control System
# =============================================================================

import sys
import os
import logging

# ── Fix Windows console encoding (emoji / UTF-8 support) ─────────────────────
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    os.environ["PYTHONIOENCODING"] = "utf-8"

# ── Make sure imports resolve from project root ───────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.config import LOG_FILE, LOGS_DIR


def setup_logging():
    """Configure system-wide logging."""
    os.makedirs(LOGS_DIR, exist_ok=True)
    logging.basicConfig(
        level    = logging.INFO,
        format   = "%(asctime)s  [%(levelname)s]  %(message)s",
        datefmt  = "%Y-%m-%d %H:%M:%S",
        handlers = [
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
        ]
    )
    logger = logging.getLogger("airport")
    logger.info("=" * 60)
    logger.info("Airport Operations Control System — STARTED")
    logger.info("=" * 60)
    return logger


def check_dependencies():
    """Verify required packages are installed."""
    missing = []
    for pkg in ["rich", "colorama"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)

    if missing:
        print(f"\n  ⚠  Missing packages: {', '.join(missing)}")
        print("  Run: pip install -r requirements.txt\n")
        sys.exit(1)


def init_data_layer():
    """Ensure all data files and directories are ready."""
    from modules.gate_manager    import _init_gates
    from modules.aircraft_manager import _init_runways
    _init_gates()
    _init_runways()


def main():
    check_dependencies()
    logger = setup_logging()

    try:
        init_data_layer()
        from menu import run_menu
        run_menu()
    except KeyboardInterrupt:
        print("\n\n  [Ctrl+C] Shutting down Airport OCS...\n")
        logger.info("System shutdown via KeyboardInterrupt.")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"Unhandled exception: {e}")
        print(f"\n  ❌ Fatal Error: {e}")
        print(f"  Check logs at: {LOG_FILE}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
