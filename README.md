# Project AETHER | Team: The Martians
**Autonomous Orbital Trajectory Engine for National Space Hackathon 2026**

## 🚀 Overview
Project AETHER is a high-fidelity orbital propagator designed to manage satellite constellations. It uses **4th-Order Runge-Kutta (RK4)** integration and accounts for **J2 Earth Oblateness** perturbations.

## 🛠️ Tech Stack
- **Backend:** FastAPI (Python)
- **Physics:** NumPy / RK4 Integration
- **Frontend:** Streamlit + PyDeck (WebGL)
- **Deployment:** Docker

## 📦 Quick Start
1. Clone the repo: `git clone <your-repo-link>`
2. Build the image: `docker build -t aether .`
3. Run the container: `docker run -p 8000:8000 -p 8501:8501 aether`
4. Access Dashboard: `http://localhost:8501`