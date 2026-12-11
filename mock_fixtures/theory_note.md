# Chapter 1 — First-Order Ordinary Differential Equations

## 1. Fundamental Concepts and Initial Value Problems

A first-order ordinary differential equation prescribes the instantaneous slope
of an unknown curve at each point $(x, y)$:

$$y' = f(x, y)$$

where $x$ is the independent variable, $y(x)$ is the unknown dependent
function, $y'$ is its first derivative with respect to $x$, and $f(x, y)$ is
the slope field. Integrating introduces one arbitrary constant $c$, defining a
one-parameter solution family fixed uniquely by an initial condition
$y(x_0) = y_0$.

## Colab Integration & Practical Exercises

* [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/ch01_sandbox.ipynb) **Chapter 1 Interactive Visual Lab (`ch01_sandbox.ipynb`)**
  * **Exercise 1:** Compare Euler's method step sizes $h \in \{0.2, 0.1, 0.05\}$ against the exact solution $y = e^x - x - 1$.
  * **Exercise 2:** Verify the fixed-rate decay curve $y(t) = 0.5 e^{-0.5 t}$ against RK4 numerical integration.

