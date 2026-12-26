# Numerical Methods Calculator

A desktop app that solves numerical analysis problems and shows the full working: every step, and a table of every iteration. Made for students who need to check how an answer was reached, not only what it is.

![Home screen with three categories: error analysis, root finding and linear systems](docs/home.png)

## What it solves

| Category | Methods |
| --- | --- |
| Root finding | Bisection, False Position, Newton-Raphson, Secant |
| Linear systems | Doolittle LU, Thomas algorithm, Jacobi, Gauss-Seidel |
| Error analysis | Absolute, relative and percentage error, significant digits, first-order Taylor, relative error of x and f(x), condition number |

## Example

Solving `x^3 - x - 1 = 0` with Newton-Raphson, starting at 1.5, takes four iterations:

![Results screen showing the root 1.3247 and a table of four iterations](docs/results.png)

## Run it

You need Python 3.8 or newer.

```bash
git clone https://github.com/Omar-rizk1/Numerical_calculator_V1.2.git
cd Numerical_calculator_V1.2/Calculator
pip install -r requirements.txt
python app.py
```

On Linux, install Tkinter first: `sudo apt install python3-tk`

## How the code is organized

```text
Calculator/
├── app.py        starts the app
├── gui/          windows, views and theme
└── methods/      the math, separate from the interface
    ├── root_finding.py
    ├── linear_systems.py
    └── errors.py
```

Built with CustomTkinter, NumPy and SymPy.
