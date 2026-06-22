"""Physical calculations for interference and diffraction patterns."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SimulationParameters:
    """User-configurable physical parameters expressed in SI units."""

    wavelength_m: float
    slit_distance_m: float
    slit_width_m: float
    screen_distance_m: float


@dataclass(frozen=True)
class PatternResult:
    """Calculated intensity curves and derived distances for the simulator."""

    position_m: np.ndarray
    interference_intensity: np.ndarray
    diffraction_intensity: np.ndarray
    combined_intensity: np.ndarray
    comparison_wavelengths_nm: np.ndarray
    comparison_intensities: list[np.ndarray]
    fringe_spacing_m: float
    first_diffraction_minimum_m: float
    interference_maxima_m: np.ndarray
    diffraction_minima_m: np.ndarray


class OpticsCalculator:
    """Compute light intensity patterns using standard small-angle optics models."""

    DEFAULT_SCREEN_HALF_WIDTH_M = 0.025
    DEFAULT_SAMPLES = 2000

    @staticmethod
    def validate(parameters: SimulationParameters) -> None:
        """Raise ValueError when any physical parameter is not strictly positive."""
        labels = {
            "longitud de onda": parameters.wavelength_m,
            "distancia entre rendijas": parameters.slit_distance_m,
            "ancho de rendija": parameters.slit_width_m,
            "distancia a la pantalla": parameters.screen_distance_m,
        }
        invalid = [name for name, value in labels.items() if value <= 0]
        if invalid:
            joined = ", ".join(invalid)
            raise ValueError(f"Los parámetros deben ser positivos: {joined}.")

    def simulate(
        self,
        parameters: SimulationParameters,
        screen_half_width_m: float = DEFAULT_SCREEN_HALF_WIDTH_M,
        samples: int = DEFAULT_SAMPLES,
    ) -> PatternResult:
        """Calculate interference, diffraction, and combined intensity patterns."""
        self.validate(parameters)
        if screen_half_width_m <= 0:
            raise ValueError("El ancho de visualización debe ser positivo.")
        if samples < 100:
            raise ValueError("La simulación necesita al menos 100 muestras.")

        position = np.linspace(-screen_half_width_m, screen_half_width_m, samples)
        theta = np.arctan2(position, parameters.screen_distance_m)
        sin_theta = np.sin(theta)

        # Double-slit interference: bright maxima occur when d sin(theta) = m lambda.
        phase = np.pi * parameters.slit_distance_m * sin_theta / parameters.wavelength_m
        interference = np.cos(phase) ** 2

        # Single-slit diffraction: minima occur when a sin(theta) = m lambda.
        beta = np.pi * parameters.slit_width_m * sin_theta / parameters.wavelength_m
        diffraction = np.sinc(beta / np.pi) ** 2

        combined = interference * diffraction
        combined = self._normalise(combined)

        comparison_wavelengths_nm = np.array([450.0, 550.0, 650.0])
        comparison = [
            self._single_slit_intensity(position, parameters, wavelength_nm * 1e-9)
            for wavelength_nm in comparison_wavelengths_nm
        ]

        fringe_spacing = parameters.wavelength_m * parameters.screen_distance_m / parameters.slit_distance_m
        first_minimum = parameters.wavelength_m * parameters.screen_distance_m / parameters.slit_width_m

        return PatternResult(
            position_m=position,
            interference_intensity=self._normalise(interference),
            diffraction_intensity=self._normalise(diffraction),
            combined_intensity=combined,
            comparison_wavelengths_nm=comparison_wavelengths_nm,
            comparison_intensities=comparison,
            fringe_spacing_m=fringe_spacing,
            first_diffraction_minimum_m=first_minimum,
            interference_maxima_m=self._positions_for_orders(
                parameters.wavelength_m,
                parameters.slit_distance_m,
                parameters.screen_distance_m,
                screen_half_width_m,
                include_zero=True,
            ),
            diffraction_minima_m=self._positions_for_orders(
                parameters.wavelength_m,
                parameters.slit_width_m,
                parameters.screen_distance_m,
                screen_half_width_m,
                include_zero=False,
            ),
        )

    @staticmethod
    def _positions_for_orders(
        wavelength_m: float,
        aperture_m: float,
        screen_distance_m: float,
        screen_half_width_m: float,
        include_zero: bool,
    ) -> np.ndarray:
        """Return visible y positions satisfying aperture·sin(theta) = m·wavelength."""
        max_order = int(np.floor(aperture_m / wavelength_m))
        orders = np.arange(-max_order, max_order + 1)
        if not include_zero:
            orders = orders[orders != 0]
        sin_theta = orders * wavelength_m / aperture_m
        valid = np.abs(sin_theta) < 1
        positions = screen_distance_m * np.tan(np.arcsin(sin_theta[valid]))
        return positions[np.abs(positions) <= screen_half_width_m]

    def _single_slit_intensity(
        self,
        position_m: np.ndarray,
        parameters: SimulationParameters,
        wavelength_m: float,
    ) -> np.ndarray:
        theta = np.arctan2(position_m, parameters.screen_distance_m)
        beta = np.pi * parameters.slit_width_m * np.sin(theta) / wavelength_m
        return self._normalise(np.sinc(beta / np.pi) ** 2)

    @staticmethod
    def _normalise(values: np.ndarray) -> np.ndarray:
        maximum = float(np.max(values))
        if maximum == 0:
            return values
        return values / maximum
