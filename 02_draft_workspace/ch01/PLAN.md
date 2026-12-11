# Chapter 1 Visualization Plan

Seven interactive visualizations (plotly + ipywidgets), grouped by section.
Section 1.7 (Existence and Uniqueness) is intentionally comment-only: its
Example 2 solution branch is OCR-garbled in the source and cannot be verified.

## Section 1.1: Basic Concepts. Modeling

Introduce ODEs, solutions, initial conditions, and the growth/decay family.

### Visualization 1: Solution curves of y' = cos x (Fig. 3)
Show the one-parameter family y = sin x + c as the integral curves of
y' = cos x, illustrating that a first-order ODE defines a *family* of
solutions and one initial condition selects a single curve.

**Equation:** y' = cos x, family y = sin x + c (Fig. 3)

**Sliders:** c (integral constant): range -4 to 4, step 0.1, default 0.

### Visualization 2: Exponential growth and decay y' = ky (Figs. 4A/4B, 5)
Show the family y = c e^{kt} for positive k (growth, Malthus's law) and
negative k (decay), with a reference curve for the chapter's decay IVP.
This is also the chapter's first exact ODE: it separates as dy/y = k dt.
The chapter's decay IVP is dy/dt = -ky, y(0) = 0.5 with particular
solution y(t) = 0.5 e^{-kt} (Eqs. (6)-(9)).

**Equation:** y' = ky, family y = c e^{kt} (Figs. 4A/4B, 5)

**Sliders:** k: range -3 to 3, step 0.1, default 0.2; c: range 0.1 to 3.0, step 0.1, default 1.0.

## Section 1.2: Geometric Meaning of y' = f(x,y). Direction Fields, Euler's Method

Direction fields and Euler's method (Table 1.1, Fig. 7, Fig. 9).

### Visualization 3: Direction field and Euler polygon for y' = y + x (Fig. 7, Table 1.1)
Overlay the direction field of the chapter's Euler example, Eq. (2):
y' = y + x, with an Euler polygon from y(0) = 0 on 0 <= x <= 1.0. Euler
steps y_1 = y_0 + h f(x_0, y_0); compare with the exact solution
y = e^x - x - 1 and reproduce Table 1.1 (error ~ 0.230 at h = 0.2, x = 1.0).

**Equation:** y' = y + x (Eq. (2)); exact solution y = e^x - x - 1

**Sliders:** h (step size): range 0.02 to 0.5, step 0.02, default 0.2; y0 (initial value): range -1 to 1, step 0.1, default 0.

### Visualization 4: Mixing tank model (Fig. 11)
Solve the chapter's mixing problem: brine with 50 g/L inflow at 1 m^3/min
into a 100 m^3 tank, outflow 1 m^3/min, giving
y' = 50 - 0.01 y = -0.01 (y - 5000), y(0) = y0, with
y(t) = 5000 - (5000 - y0) e^{-0.01 t} (Eqs. (4)-(5), Fig. 11).
Show the approach to the saturation value 5000 g from below.

**Equation:** y' = 50 - 0.01 y (Sec. 1.3 example; shown here as the first modeling application)

**Sliders:** y0 (initial grams of salt): range 0 to 2000, step 50, default 100; T (time horizon, min): range 200 to 2000, step 100, default 1000.

## Section 1.3: Separable ODEs. Modeling

Separation of variables is used implicitly in Vis 2 and Vis 4; the section's
own figures are covered by the mixing visualization above. No additional
visualization is required here.

## Section 1.4: Exact ODEs. Integrating Factors

Exactness test and potential function (Fig. 17).

### Visualization 5: Exact-ODE solution curves as level sets of u (Fig. 17, Ex. 2)
Plot the level curves of the potential function for the chapter's exact ODE
(cos y cosh x + 1) dx - sin y cosh x dy = 0, whose potential is
u = cos y cosh x + x. Highlight the particular level c through the IVP
y(1) = 2, where c = cos(2) cosh(1) + 1 ~= 0.358. Window 0 <= x <= 3,
0 <= y <= 2.5.

**Equation:** (cos y cosh x + 1) dx - sin y cosh x dy = 0 (Ex. 2, Fig. 17); u = cos y cosh x + x

**Sliders:** c (level of the potential): range 0 to 3, step 0.01, default 0.358.

## Section 1.5: Linear ODEs. Bernoulli Equation. Population Dynamics

Linear first-order ODEs and the logistic model (Fig. 21).

### Visualization 6: Logistic growth y' = Ay - By^2 (Fig. 21)
Solve the chapter's logistic equation with A = 4, B = 1:
y' = Ay - By^2, y(0) = y0, with solution y = 1 / (c e^{-A t} + B/A),
c = 1/y0 - B/A. Show carrying capacity A/B = 4 as the stable equilibrium,
y = 0 as unstable, and the S-curve approach from y0 < 4 and the decline
from y0 > 4 (Fig. 21). Window x-axis t, y-axis 0 to 8.

**Equation:** y' = Ay - By^2 with A = 4, B = 1 (Sec. 1.5, Fig. 21)

**Sliders:** y0 (initial population): range 0.2 to 8, step 0.2, default 1; T (time horizon): range 2 to 10, step 0.5, default 4.

## Section 1.6: Orthogonal Trajectories

Orthogonal families of curves (Fig. 24).

### Visualization 7: Orthogonal trajectories of confocal conics (Fig. 24)
Plot the family of ellipses 1/2 x^2 + y^2 = c (c > 0) and its orthogonal
trajectories y = +/- c* x^2. The ellipse family satisfies Eq. (2):
y' = -x / (2 y); orthogonality requires Eq. (3): y'_orth = 2 y / x, whose
integral curves are the parabolas y = +/- c* x^2 (Fig. 24). Window
-6 <= x <= 6, -4 <= y <= 4.

**Equation:** family 1/2 x^2 + y^2 = c; orthogonal trajectories y = +/- c* x^2 (Fig. 24)

**Sliders:** c (ellipse parameter): range 0.5 to 8, step 0.5, default 2; k (parabola scale): range -2 to 2, step 0.1, default 0.5.

## Section 1.7: Existence and Uniqueness of Solutions for Initial Value Problems

Comment-only (0 visualizations): Example 2 (y' = 2 sqrt|y|, y(0) = 0) has an
OCR-garbled printed solution branch that cannot be verified, so no
visualization is planned for this section.
