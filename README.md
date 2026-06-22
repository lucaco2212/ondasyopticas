# Simulador de Interferencia y Difracción de la Luz

Aplicación educativa de escritorio creada con **Python**, **PyQt6**, **NumPy** y **Matplotlib** para visualizar cómo cambian los patrones luminosos al modificar parámetros físicos de interferencia y difracción.

## Funciones principales

- Interferencia de doble rendija con la relación `d·sin(θ) = m·λ`.
- Difracción de rendija simple con la relación `a·sin(θ) = m·λ`.
- Ingreso de longitud de onda, distancia entre rendijas, ancho de rendija y distancia a la pantalla.
- Gráficos de intensidad normalizada versus posición en la pantalla con marcadores de máximos y mínimos visibles.
- Comparación de patrones para longitudes de onda de 450 nm, 550 nm y 650 nm.
- Cálculo de distancia entre franjas brillantes, máximos de interferencia visibles, mínimos de difracción visibles y posición del primer mínimo.
- Exportación del gráfico y un resumen de resultados.

## Estructura del proyecto

```text
.
├── main.py                 # Punto de entrada de la aplicación
├── requirements.txt        # Dependencias del proyecto
└── simulator/
    ├── calculations.py     # Cálculos físicos y validación
    ├── plotting.py         # Integración de Matplotlib con PyQt6
    └── ui.py               # Interfaz gráfica orientada a objetos
└── tests/                  # Pruebas unitarias de cálculos físicos
```

## Instalación

1. Crea y activa un entorno virtual:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

## Uso

Ejecuta la aplicación con:

```bash
python main.py
```

En la ventana principal puedes ajustar:

- **Longitud de onda λ (nm)**: color de la luz incidente.
- **Distancia entre rendijas d (mm)**: separación usada para el patrón de interferencia.
- **Ancho de rendija a (mm)**: apertura que controla la envolvente de difracción.
- **Distancia a pantalla L (m)**: distancia de propagación hasta la pantalla.

Los gráficos se actualizan automáticamente al editar un valor y también puedes pulsar **Simular** para recalcular manualmente. Usa **Exportar resultados** para guardar la figura en PNG o PDF y un archivo de texto con el resumen numérico.

## Notas físicas

El simulador usa intensidad normalizada. Para posiciones pequeñas respecto a la distancia de pantalla, la separación aproximada entre franjas brillantes es:

```text
Δy ≈ λL / d
```

La posición aproximada del primer mínimo de difracción es:

```text
y₁ ≈ λL / a
```
