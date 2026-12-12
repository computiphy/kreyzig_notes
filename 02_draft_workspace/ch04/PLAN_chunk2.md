<!-- Chapter 4 plan overview: 8 interactive Plotly visualizations with
     native client-side sliders (method="restyle" on the active traces
     only), covering Secs. 4.0, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6. Sec. 4.0 is
     an explicitly reference-only section, so it receives one foundational
     visualization; Sec. 4.1 receives two (modeling + reduction of an
     n-th order ODE to a system). All equations are quoted from
     01_chapters/ch04.md (OCR-garbled source; formulas restored to clean
     LaTeX exactly as printed in the chapter). -->

## Section 4.0: For Reference: Basics of Matrices and Vectors

Section 4.0 is the chapter's reference toolbox. A linear system
$y_1' = a_{11}y_1 + a_{12}y_2,\; y_2' = a_{21}y_1 + a_{22}y_2$ (Eq. 1) is
exactly the vector equation $y' = Ay$ (Eq. 7); the matrix $A$ is
nonsingular exactly when $\det A = a_{11}a_{22} - a_{12}a_{21} \neq 0$
(Eqs. 9, 10); and the eigenvalue problem $Ax = \lambda x$ (Eq. 12) with
characteristic equation $\lambda^2 - (a_{11} + a_{22})\lambda +
(a_{11}a_{22} - a_{12}a_{21}) = 0$ (Eq. 15) will drive the whole
phase-plane analysis of Sec. 4.3. Seeing the matrix as a geometric action
on the plane makes every later symbol concrete.

### Visualization 1: The 2×2 matrix as a linear map of the plane (Eqs. 7, 9, 10, 15)

**Equation:** $y' = Ay$, $A = \begin{pmatrix} a_{11} & a_{12} \\ a_{21} & a_{22} \end{pmatrix}$, $\det A = a_{11}a_{22} - a_{12}a_{21}$, eigenvalues from $\det(A - \lambda I) = 0$

**Sliders:** a11 (-4.0..4.0), a12 (-4.0..4.0), a21 (-4.0..4.0), a22 (-4.0..4.0); defaults reproduce Example 1's matrix $A = \begin{pmatrix} -4.0 & 4.0 \\ -1.6 & 1.2 \end{pmatrix}$ (step 0.1).

Show a plotly 2D scatter of the image of the unit square's boundary and the
unit circle under the linear map $A$ (the gray ghost is the pre-image), with
the two eigenvector directions of Example 1's matrix marked as dashed rays
when the eigenvalues are real. Dragging the four entries deforms the
parallelogram live while a readout shows $\det A$; the "aha" is that
$|\det A|$ is exactly the area-scaling factor of the square, that sliding
toward $\det A = 0$ collapses the parallelogram onto a line (the singular
case where $A^{-1}$ fails to exist, Eq. 9), and — at Example 1's default —
the parallelogram's edges stay on the fixed dashed eigen-directions
$\lambda_1 = -2.0$ and $\lambda_2 = -0.8$ (Eq. 17), which are precisely the
directions a solution $y = c\,x^{(i)}e^{\lambda_i t}$ can move along.
