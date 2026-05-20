# Coil Cooling Digital Twin

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red?logo=streamlit&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-optimize-blue?logo=scipy&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

Graduation project — an interactive Streamlit dashboard for **coil cooling system simulation and model validation**. Renders a live 2D CAD view of an 8-fan coil assembly, runs a digital twin simulation, and validates the model against real measurement data.

---

## Features

| Feature | Description |
|---|---|
| **CAD visualisation** | Live 2D render of coil + 8-fan layout, colour-mapped to temperature |
| **Digital twin** | Animated simulation of coil temperature and fan response over time |
| **Model validation** | Upload real measurement CSV → computes MSE against the simulated model |
| **Parameter control** | Sidebar sliders for temperature range, fan speed, and simulation settings |
| **Export** | Animated output via imageio (GIF/video) |

---

## Tech Stack

| Library | Role |
|---|---|
| `streamlit` | Web dashboard and interactive controls |
| `numpy` | Numerical simulation and data generation |
| `scipy.optimize` | Parameter fitting and optimisation |
| `scikit-learn` | MSE calculation for model validation |
| `matplotlib` | CAD-style coil/fan visualisation and charts |
| `imageio` | Animation export |

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/salamon30/cool-cooling.git
cd cool-cooling

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install streamlit numpy scipy scikit-learn matplotlib imageio pandas

# 4. Run
streamlit run bobin_arayuz.py
# → http://localhost:8501
```

---

## How It Works

```
Real Measurement CSV
        ↓
  Date & Sensor Parsing  →  MSE vs. Simulated Model
        ↓
  Digital Twin Simulation
        ↓
  8-Fan CAD Animation  →  Temperature colour map (coolwarm)
```

The dashboard has two modes:

- **Model Validation** (sidebar) — upload a CSV with timestamped temperature readings; the app fits the simulation model and reports MSE.
- **Digital Twin Simulation** — run the animated coil + fan system forward in time with adjustable parameters.

---

## Project Context

Built as a graduation project to demonstrate digital twin methodology for thermal/cooling systems. The coil-and-fan assembly is modelled with SciPy optimisation to match real operating data, providing a foundation for predictive maintenance and energy efficiency analysis.

---

## Author

**Recep Uzun** — AI Master's Student @ Deggendorf Institute of Technology

[![LinkedIn](https://img.shields.io/badge/LinkedIn-recep--ulas--uzun-0077b5?logo=linkedin)](https://www.linkedin.com/in/recep-ulas-uzun/)
[![GitHub](https://img.shields.io/badge/GitHub-salamon30-181717?logo=github)](https://github.com/salamon30)
