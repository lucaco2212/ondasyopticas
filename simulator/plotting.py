"""Matplotlib widgets and plotting helpers for optics results."""

from __future__ import annotations

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from simulator.calculations import PatternResult


class OpticsPlotCanvas(FigureCanvas):
    """Canvas that renders intensity curves inside the PyQt6 interface."""

    def __init__(self) -> None:
        self.figure = Figure(figsize=(10, 7), tight_layout=True)
        super().__init__(self.figure)
        self._build_axes()

    def _build_axes(self) -> None:
        self.ax_patterns = self.figure.add_subplot(2, 1, 1)
        self.ax_comparison = self.figure.add_subplot(2, 1, 2)

    def plot(self, result: PatternResult) -> None:
        """Draw the complete simulation result."""
        x_mm = result.position_m * 1000
        self.ax_patterns.clear()
        self.ax_comparison.clear()

        self.ax_patterns.plot(x_mm, result.combined_intensity, label="Interferencia + difracción", color="#0b5ed7")
        self.ax_patterns.plot(x_mm, result.interference_intensity, "--", label="Interferencia", color="#198754", alpha=0.85)
        self.ax_patterns.plot(x_mm, result.diffraction_intensity, ":", label="Difracción", color="#dc3545", linewidth=2)
        self.ax_patterns.set_title("Intensidad vs posición en la pantalla")
        self.ax_patterns.set_xlabel("Posición (mm)")
        self.ax_patterns.set_ylabel("Intensidad normalizada")
        self.ax_patterns.set_ylim(-0.05, 1.05)
        self.ax_patterns.grid(True, alpha=0.25)
        for maximum_m in result.interference_maxima_m:
            self.ax_patterns.axvline(maximum_m * 1000, color="#198754", alpha=0.10, linewidth=0.8)
        for minimum_m in result.diffraction_minima_m:
            self.ax_patterns.axvline(minimum_m * 1000, color="#dc3545", alpha=0.14, linewidth=0.8)
        self.ax_patterns.legend(loc="upper right")

        for wavelength_nm, intensity in zip(result.comparison_wavelengths_nm, result.comparison_intensities):
            self.ax_comparison.plot(x_mm, intensity, label=f"{wavelength_nm:.0f} nm")
        self.ax_comparison.set_title("Comparación de difracción para distintas longitudes de onda")
        self.ax_comparison.set_xlabel("Posición (mm)")
        self.ax_comparison.set_ylabel("Intensidad normalizada")
        self.ax_comparison.set_ylim(-0.05, 1.05)
        self.ax_comparison.grid(True, alpha=0.25)
        self.ax_comparison.legend(loc="upper right")

        self.draw_idle()

    def save(self, path: str) -> None:
        """Export the current Matplotlib figure to an image file."""
        self.figure.savefig(path, dpi=160)
