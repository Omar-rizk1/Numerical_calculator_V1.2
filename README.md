# NumericalMethods_calculator_V1.2

A Python-based graphical calculator specifically designed for solving Numerical Methods problems. Unlike standard calculators, this application provides **detailed, step-by-step solutions and iteration tables**, making it an excellent tool for studying and verifying numerical analysis techniques.

Built with Python and a modern graphical user interface using `CustomTkinter`. Under the hood, it harnesses the power of `numpy` for robust matrix operations and `sympy` for symbolic mathematical expressions.

---

## Features

The calculator supports two main categories of numerical methods:

### 1. Root Finding Methods
Solve for $f(x) = 0$ using iterative algorithms:

- **Bisection Method:** Bracket-based root finding technique.  
- **False Position:** Bracket-based method leveraging linear interpolation.  
- **Newton-Raphson Method:** Open method utilizing first-order derivatives evaluated via symbolic differentiation.  
- **Secant Method:** Open method using secant lines for approximation.  

---

### 2. Linear Systems
Solve systems of linear equations ($Ax = b$):

- **Doolittle LU Decomposition:** Direct method separating the matrix into Lower and Upper triangular matrices.  
- **Thomas Algorithm:** Highly efficient direct method specialized for tridiagonal matrix systems.  
- **Jacobi Iteration:** Iterative method for diagonally dominant systems.  
- **Gauss-Seidel Iteration:** Improved iterative method utilizing updated values immediately.  

---

### Code Structure
```bash
├── app.py
├── gui/
│   ├── main_window.py
│   ├── home_view.py
│   ├── input_view.py
│   └── ...
├── methods/
│   ├── root_finding.py
│   ├── linear_systems.py
│   └── errors.py
```
## Installation

### Prerequisites
Make sure you have **Python 3.8+** installed on your system.

### Install Dependencies

Clone this repository and install the required Python packages using:

```bash
pip install -r requirements.txt
```
