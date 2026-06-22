"""Entry point for the Light Interference and Diffraction Simulator."""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from simulator.ui import LightSimulatorWindow


def main() -> int:
    """Start the PyQt6 application."""
    app = QApplication(sys.argv)
    window = LightSimulatorWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
