"""Windows entry point for FilePilot."""
import sys
import tempfile
import tkinter as tk
from pathlib import Path
from unittest.mock import patch

from app import apply, gui, new_log, plan


def self_test():
    def check_window(window):
        window.withdraw()
        window.update()
        assert "FilePilot" in window.title()
        window.destroy()

    with patch.object(tk.Tk, "mainloop", check_window):
        gui()
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp).resolve()
        (folder / "Акт.txt").write_text("1")
        (folder / "Бланк.txt").write_text("2")
        pairs = plan(folder, "item_", 1, ".txt")
        assert len(pairs) == 2
        log = new_log(folder)
        assert apply(pairs, log) == 2
        assert (folder / "item_0001.txt").read_text() == "1"
        assert (folder / "item_0002.txt").read_text() == "2"
        assert log.exists()


def checked_test(check):
    """Avoid an unhandled GUI error dialog on a headless CI worker."""
    try:
        check()
    except Exception:
        import traceback
        Path("self-test-error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise SystemExit(1)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        checked_test(self_test)
    else:
        gui()
