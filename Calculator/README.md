# Numerical Methods Calculator

A Python-based graphical calculator specifically designed for solving Numerical Methods problems. Unlike standard calculators, this application provides **detailed, step-by-step solutions and iteration tables**, making it an excellent tool for studying and verifying numerical analysis techniques.

Built with Python and a modern graphical user interface using `CustomTkinter`. Under the hood, it harnesses the power of `numpy` for robust matrix operations and `sympy` for symbolic mathematical expressions.

## Features

The calculator supports two main categories of numerical methods:

### 1. Root Finding Methods
Solve for $f(x) = 0$ using iterative algorithms:
* **Bisection Method:** Bracket-based root finding technique.
* **False Position (Regula Falsi):** Bracket-based method leveraging linear interpolation.
* **Newton-Raphson Method:** Open method utilizing first-order derivatives evaluated via symbolical differentiation.
* **Secant Method:** Open method using secant lines for approximation.

### 2. Linear Systems
Solve systems of linear equations ($Ax = b$):
* **Doolittle LU Decomposition:** Direct method separating the matrix into Lower and Upper triangular matrices.
* **Thomas Algorithm:** Highly efficient direct method specialized for Tridiagonal Matrix systems.
* **Jacobi Iteration:** Iterative method for diagonally dominant systems.
* **Gauss-Seidel Iteration:** Improved iterative method utilizing updated values immediately.

## Installation

### Prerequisites
Make sure you have Python 3.8+ installed on your system.

### Install Dependencies
Clone this repository and install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
```

*Dependencies include:*
* `customtkinter` (>=5.2.0) for the modern dark/light mode graphical interface.
* `numpy` (>=1.24.0) for array and matrix computations.
* `sympy` (>=1.12) for parsing and optionally differentiating mathematical expressions.

## Usage

Start the application by running the `app.py` entry-point script:

```bash
python app.py
```

1. **Select a Category:** Choose between Root Finding or Linear Systems.
2. **Choose a Method:** Pick the specific algorithm you want to use.
3. **Input Parameters:** 
   * Enter mathematical expressions (e.g., `x^3 - x - 2`, `sin(x) * e^x`).
   * Enter matrices and vectors for linear systems.
   * Provide necessary bounds, initial guesses, and tolerance levels.
4. **Calculate:** View the converged answer alongside a detailed, step-by-step breakdown of the iterations and generated errors.

## Code Structure

* **`app.py`:** The main entry point to start the GUI.
* **`gui/`:** Contains all the CustomTkinter view components (`main_window.py`, `home_view.py`, `input_view.py`, etc.) and theming configurations.
* **`methods/`:** The mathematical calculation backend.
    * `root_finding.py`: Implementations for root-finding algorithms.
    * `linear_systems.py`: Implementations for linear system solvers.
    * `errors.py`: Error handling models and logic.

## License

This project is open-source. Feel free to use, study, and modify the code as you need!
