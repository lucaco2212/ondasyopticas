"""PyQt6 user interface for the light interference and diffraction simulator."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from simulator.calculations import OpticsCalculator, PatternResult, SimulationParameters
from simulator.plotting import OpticsPlotCanvas


class LightSimulatorWindow(QMainWindow):
    """Main window with parameter inputs, plots, and export actions."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Simulador de Interferencia y Difracción de la Luz")
        self.resize(1180, 760)
        self.calculator = OpticsCalculator()
        self.last_result: PatternResult | None = None

        self.wavelength_input = QLineEdit("550")
        self.slit_distance_input = QLineEdit("0.25")
        self.slit_width_input = QLineEdit("0.08")
        self.screen_distance_input = QLineEdit("1.50")
        self.summary_label = QLabel("Presiona Simular para calcular el patrón luminoso.")
        self.summary_label.setWordWrap(True)
        self.plot_canvas = OpticsPlotCanvas()
        self.auto_simulation_timer = QTimer(self)
        self.auto_simulation_timer.setSingleShot(True)
        self.auto_simulation_timer.setInterval(350)
        self.auto_simulation_timer.timeout.connect(self.run_simulation)

        self._build_layout()
        self._connect_live_updates()
        self.run_simulation()

    def _build_layout(self) -> None:
        central = QWidget(self)
        root = QHBoxLayout(central)
        root.addWidget(self._parameter_panel(), stretch=0)
        root.addWidget(self.plot_canvas, stretch=1)
        self.setCentralWidget(central)

    def _parameter_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        form_group = QGroupBox("Parámetros físicos")
        form = QFormLayout(form_group)
        form.addRow("Longitud de onda λ (nm):", self.wavelength_input)
        form.addRow("Distancia entre rendijas d (mm):", self.slit_distance_input)
        form.addRow("Ancho de rendija a (mm):", self.slit_width_input)
        form.addRow("Distancia a pantalla L (m):", self.screen_distance_input)
        layout.addWidget(form_group)

        simulate_button = QPushButton("Simular")
        simulate_button.clicked.connect(self.run_simulation)
        export_button = QPushButton("Exportar resultados")
        export_button.clicked.connect(self.export_results)
        layout.addWidget(simulate_button)
        layout.addWidget(export_button)

        explanation = QLabel(
            "Ecuaciones usadas:\n"
            "• Interferencia: d·sin(θ) = m·λ\n"
            "• Difracción: a·sin(θ) = m·λ\n\n"
            "El gráfico superior combina franjas de doble rendija con la envolvente de rendija simple."
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        layout.addWidget(self.summary_label)
        return panel

    def _connect_live_updates(self) -> None:
        """Refresh the simulation shortly after the user edits any parameter."""
        for input_widget in (
            self.wavelength_input,
            self.slit_distance_input,
            self.slit_width_input,
            self.screen_distance_input,
        ):
            input_widget.textChanged.connect(self.auto_simulation_timer.start)

    def run_simulation(self) -> None:
        """Validate input, calculate curves, and refresh the plot area."""
        try:
            parameters = self._read_parameters()
            result = self.calculator.simulate(parameters)
        except ValueError as error:
            QMessageBox.warning(self, "Datos inválidos", str(error))
            return

        self.last_result = result
        self.plot_canvas.plot(result)
        maxima = self._format_positions(result.interference_maxima_m)
        minima = self._format_positions(result.diffraction_minima_m)
        self.summary_label.setText(
            "Resultados principales:\n"
            f"• Distancia entre franjas brillantes: {result.fringe_spacing_m * 1000:.3f} mm\n"
            f"• Primer mínimo de difracción: ±{result.first_diffraction_minimum_m * 1000:.3f} mm\n"
            f"• Máximos de interferencia visibles: {maxima}\n"
            f"• Mínimos de difracción visibles: {minima}\n"
            "• Intensidades normalizadas entre 0 y 1."
        )

    def export_results(self) -> None:
        """Export the graph and a text summary selected by the user."""
        if self.last_result is None:
            QMessageBox.information(self, "Sin resultados", "Ejecuta una simulación antes de exportar.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Exportar resultados",
            "resultados_simulacion.png",
            "Imagen PNG (*.png);;PDF (*.pdf)",
        )
        if not path:
            return

        self.plot_canvas.save(path)
        summary_path = Path(path).with_suffix(".txt")
        summary_path.write_text(self.summary_label.text(), encoding="utf-8")
        QMessageBox.information(
            self,
            "Exportación completa",
            f"Gráfico guardado en:\n{path}\n\nResumen guardado en:\n{summary_path}",
        )

    @staticmethod
    def _format_positions(positions_m) -> str:
        """Format selected screen positions in millimetres for the summary panel."""
        if len(positions_m) == 0:
            return "ninguno dentro del rango graficado"
        limited = positions_m[:9]
        formatted = ", ".join(f"{position * 1000:.2f} mm" for position in limited)
        if len(positions_m) > len(limited):
            formatted += ", …"
        return formatted

    def _read_parameters(self) -> SimulationParameters:
        """Convert friendly UI units to SI units and validate numeric input."""
        try:
            wavelength_nm = float(self.wavelength_input.text().replace(",", "."))
            slit_distance_mm = float(self.slit_distance_input.text().replace(",", "."))
            slit_width_mm = float(self.slit_width_input.text().replace(",", "."))
            screen_distance_m = float(self.screen_distance_input.text().replace(",", "."))
        except ValueError as exc:
            raise ValueError("Ingresa solo valores numéricos en todos los campos.") from exc

        return SimulationParameters(
            wavelength_m=wavelength_nm * 1e-9,
            slit_distance_m=slit_distance_mm * 1e-3,
            slit_width_m=slit_width_mm * 1e-3,
            screen_distance_m=screen_distance_m,
        )
