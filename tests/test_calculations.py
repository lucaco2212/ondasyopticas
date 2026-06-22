"""Regression tests for the optics calculations."""

from __future__ import annotations

import unittest

import numpy as np

from simulator.calculations import OpticsCalculator, SimulationParameters


class OpticsCalculatorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.calculator = OpticsCalculator()
        self.parameters = SimulationParameters(
            wavelength_m=550e-9,
            slit_distance_m=0.25e-3,
            slit_width_m=0.08e-3,
            screen_distance_m=1.5,
        )

    def test_simulation_returns_normalised_patterns_and_expected_distances(self) -> None:
        result = self.calculator.simulate(self.parameters, samples=500)

        self.assertEqual(result.position_m.size, 500)
        self.assertAlmostEqual(float(np.max(result.combined_intensity)), 1.0)
        self.assertAlmostEqual(result.fringe_spacing_m, 0.0033)
        self.assertAlmostEqual(result.first_diffraction_minimum_m, 0.0103125)
        self.assertGreater(result.interference_maxima_m.size, 0)
        self.assertGreater(result.diffraction_minima_m.size, 0)

    def test_rejects_non_positive_values(self) -> None:
        invalid = SimulationParameters(
            wavelength_m=0,
            slit_distance_m=0.25e-3,
            slit_width_m=0.08e-3,
            screen_distance_m=1.5,
        )

        with self.assertRaises(ValueError):
            self.calculator.simulate(invalid)


if __name__ == "__main__":
    unittest.main()
