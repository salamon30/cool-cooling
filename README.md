# AI-Enhanced Digital Twin — Smart Fan-Coil Cooling Optimization

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red?logo=streamlit&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-optimize-blue?logo=scipy&logoColor=white)
![ML](https://img.shields.io/badge/ML-Temperature_Prediction-orange)
![License](https://img.shields.io/badge/license-MIT-green)

**Industry collaboration with [Borçelik](https://www.borcam.com/)** — an AI-enhanced digital twin for HVAC-type fan-coil cooling systems. Combines ML-based temperature prediction, PID thermal control, and real-time Streamlit visualisation to demonstrate energy-efficient cooling optimisation.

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

Developed in collaboration with **Borçelik** (steel manufacturing, part of Arcelor Mittal group) as a graduation project at Kadir Has University. The goal: apply digital twin methodology to an industrial fan-coil cooling system to enable predictive maintenance and energy efficiency analysis.

Key engineering contributions:
- ML temperature prediction model trained on real operating data from Borçelik's production environment
- PID-based thermal control loop implemented in Python/MATLAB/Simulink
- SciPy parameter fitting to align the simulated model with measured sensor readings
- Real-time dashboard enabling plant engineers to validate model accuracy via CSV upload

---

## Author

**Recep Uzun** — AI Master's Student @ Deggendorf Institute of Technology

[![LinkedIn](https://img.shields.io/badge/LinkedIn-recep--ulas--uzun-0077b5?logo=linkedin)](https://www.linkedin.com/in/recep-ulas-uzun/)
[![GitHub](https://img.shields.io/badge/GitHub-salamon30-181717?logo=github)](https://github.com/salamon30)
