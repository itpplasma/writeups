# Force residuals as error measures for 3D equilibria

Question: does the pointwise force residual \(\mathbf F=\mathbf J\times\mathbf B-\nabla p\) of a computed fixed-boundary equilibrium measure its error? How do VMEC, GVEC, DESC and two discretisations of the finite-element code [MILCA](https://github.com/itpplasma/milca) differ in the residual they drive to zero and in the one they report? The two MILCA discretisations are VMEC mode, a Lagrangian map from reference flux coordinates to space, and CEMV, the inverse map from space into a flux disc.

- The strong residual is a valid error indicator, but in a norm unsuited to an acceptance threshold. Its unweighted RMS amplifies the field error by the inverse cell size, it misses the face jumps of \(C^0\) elements, and no error bound follows from it for ideal MHD.
- It is not noise. In the MILCA example below it found an error of 11 µm near the wall that the energy and refinement at a fixed wall-angle order did not show.
- VMEC, GVEC and MILCA make the energy stationary and evaluate the strong residual afterwards. DESC by default minimises it at its nodes. That split, not the residual itself, is the substance of the objections to DESC's residual.
- GVEC follows VMEC's principle with a conforming radial B-spline discretisation.

## Model

Units with \(\mu_0=1\).

Fixed-boundary nested-surface ideal MHD with prescribed toroidal flux \(\Phi\), poloidal flux \(\chi\), rotational transform \(\iota=\chi'/\Phi'\) and pressure \(p(s)\), where \(s\) is the normalised toroidal flux and a prime is \(d/ds\). A map \(\mathbf x(\boldsymbol\xi)\) carries reference coordinates \(\boldsymbol\xi=(s,\theta,\varphi)\) to physical space.

The field is the frozen-in transport of a fixed reference flux density \(\mathbf b(\boldsymbol\xi)\), which encodes \(\Phi\) and \(\iota\):

\[
\mathbf B=\frac{(\partial\mathbf x/\partial\boldsymbol\xi)\,\mathbf b}{\det(\partial\mathbf x/\partial\boldsymbol\xi)},
\qquad
W[\mathbf x]=\int\Big(\frac{B^2}{2}-p\Big)\,dV .
\tag{1}
\]

VMEC, GVEC and DESC write the same field through a stream function \(\lambda\), as \(\mathbf B=\Phi'\nabla s\times\nabla(\theta+\lambda)-\chi'\nabla s\times\nabla\varphi\) (source correspondences: [VMEC](vmec2000_equilibrium_source_correspondence.md), [GVEC](gvec_equilibrium_source_correspondence.md)).

For a displacement \(\boldsymbol\zeta\) with \(\boldsymbol\zeta\cdot\mathbf n=0\) on the wall, the first variation is

\[
\delta W[\mathbf x;\boldsymbol\zeta]=-\int\mathbf F\cdot\boldsymbol\zeta\,dV,
\qquad
\mathbf F=\mathbf J\times\mathbf B-\nabla p=\nabla\cdot\mathsf T,
\qquad
\mathsf T=\mathbf B\mathbf B-\Big(\frac{B^2}{2}+p\Big)\mathsf I .
\tag{2}
\]

| residual | definition | vanishes at |
|---|---|---|
| weak | \(r_h(\boldsymbol\zeta_h)=\delta W[\mathbf x_h;\boldsymbol\zeta_h]\) for all \(\boldsymbol\zeta_h\) in the trial space \(V_h\) | the discrete stationary point, to solver tolerance |
| collocation | \(\mathbf F(\mathbf x_h)\) at the solver's nodes | a solution of the collocation equations |
| strong | \(\mathbf F(\mathbf x_h)\) at independent points, as an RMS over the volume or over bands of \(s\) | only the exact equilibrium |

The reported measure is the normalised strong residual

\[
\eta_B=\frac{\|\mathbf F\|_{\Omega}}{\|\nabla(B^2/2)\|_{V}} ,
\]

with \(L^2\) norms over a region \(\Omega\), the volume \(V\) or a band of \(s\). With pressure, \(\eta_p=\|\mathbf F\|_\Omega/\|\nabla p\|_V\).

## Forward propagation: from map error to residual

Let \(\mathbf x_h\) be the discrete solution, with element degree \(k\) and cell size \(h\), and let \(\mathbf e=\mathbf x-\mathbf x_h\) be its error, with size \(e\). For a smooth exact solution, assume that \(\mathbf x_h\) converges at the approximation order of the basis:

\[
\|\mathbf e\|=O(h^{k+1}),\qquad \|\nabla\mathbf e\|=O(h^k).
\tag{3}
\]

This is an assumption, not a Galerkin estimate. \(W\) depends on the tangential part of \(\partial\mathbf x/\partial s\) only through the Jacobian, it is invariant under relabellings, and with magnetic shear its second variation has the continuous spectrum at zero, so it is not coercive in \(H^1\). The data below test (3) case by case.

The field takes one derivative of the map, through (1):

\[
\mathbf e_B=\mathbf B(\mathbf x)-\mathbf B(\mathbf x_h)=O(h^k).
\tag{4}
\]

The current takes one more, inside each cell:

\[
\mathbf e_J=\nabla\times\mathbf e_B=O(h^{k-1}).
\tag{5}
\]

For a \(C^0\) map, the tangential \(\mathbf B_h\) jumps across cell faces by \([\![\mathbf n\times\mathbf B_h]\!]=O(h^k)\). The distributional curl therefore also has face sheets, which a cell-interior evaluation does not see.

Since \(\mathbf F(\mathbf x)=0\), linearising gives

\[
\mathbf F(\mathbf x_h)=\mathbf F(\mathbf x_h)-\mathbf F(\mathbf x)=\mathbf e_J\times\mathbf B+\mathbf J\times\mathbf e_B+O(e^2)=O(h^{k-1}).
\tag{6}
\]

The exact solution is stationary, \(\delta W[\mathbf x;\mathbf e]=0\), if \(\mathbf e\cdot\mathbf n=0\) on the wall. The energy error is then quadratic:

\[
W(\mathbf x_h)-W(\mathbf x)=\tfrac12\,\delta^2W[\mathbf e,\mathbf e]+O(e^3)=O(h^{2k}).
\tag{7}
\]

An isoparametric wall of degree \(k\) violates \(\mathbf e\cdot\mathbf n=0\). It displaces the boundary by \(\delta_n=O(h^{k+1})\) and adds a first-order term:

\[
|\delta W_{\rm wall}|\le\oint\Big(\frac{B^2}{2}+p\Big)\,|\delta_n|\,dA=O(h^{k+1}),
\tag{7a}
\]

which dominates (7) for \(k\ge2\).

The orders, from slowest to fastest, are \(k-1\) for the residual, \(k\) for the field, \(k+1\) for the positions and \(\min(2k,k+1)\) for the energy on an interpolated wall.

The constant in (6) is set by the cell scale. A field error that varies within a cell obeys \(|\nabla\mathbf e_B|\approx c\,|\mathbf e_B|/h\). With \(|\nabla(B^2/2)|\approx B^2/R\), where \(R\) is the major radius, this gives

\[
\eta_B\approx c\,\frac{R}{h}\,\frac{|\mathbf e_B|}{B}.
\tag{8}
\]

Example: with \(R\approx1\) m and cells of \(h\approx1\) to 2 cm, a relative field error of order \(10^{-4}\) gives \(\eta_B\) of order \(10^{-2}\).

(8) compares magnitudes of the vector error. \(\delta|B|\) can be much smaller when the error lies mainly along \(\mathbf B\). For a spectral basis truncated at poloidal mode number \(M\) on a minor radius \(a\), the factor \(R/h\) becomes \(MR/a\) (Bernstein inequality), and convergence stays exponential for analytic solutions.

VMEC's radial finite differences form \(J\) from twice-differenced data on the full and half meshes. Near the axis this gives \(\eta_B=O(1)\) independently of (8). On a quasi-axisymmetric case at 101 surfaces this holds in the six surfaces next to the axis ([MILCA flux-map note](https://github.com/itpplasma/milca/blob/main/docs/flux-map.md), "Force-balance residual, independent of the energy").

A strong toroidal field increases \(\eta_B\) at fixed \(\mathbf e_B\). For an exact Solov'ev state with \(RB_\varphi\) raised tenfold, \(\eta_B\) grows 3.8 times at the same field error (same section).

## Backward propagation: from residual to an error indicator

The stress \(\mathsf T_h\) of a \(C^0\) map jumps across cell faces, because the tangential \(\mathbf B_h\) is discontinuous there. Since \(\delta W[\mathbf x;\mathbf e]=0\), \(\delta^2W[\mathbf e,\mathbf e]=-\delta W[\mathbf x_h;\mathbf e]+O(e^3)\). Integrating \(\delta W[\mathbf x_h;\mathbf e]\) by parts cell by cell, with \(\mathbf e\cdot\mathbf n=0\) on the wall and each interior face \(E\) oriented by a unit normal \(\mathbf n\), gives cell and face terms. Galerkin orthogonality, \(r_h(\boldsymbol\zeta_h)=0\) for all \(\boldsymbol\zeta_h\in V_h\), allows any interpolant \(\Pi_h\mathbf e\) to be subtracted:

\[
\delta^2W[\mathbf e,\mathbf e]\approx\sum_T\int_T\mathbf F_h\cdot(\mathbf e-\Pi_h\mathbf e)\,dV
+\sum_E\int_E[\![\mathsf T_h\mathbf n]\!]\cdot(\mathbf e-\Pi_h\mathbf e)\,dA .
\tag{9}
\]

Here \(T\) runs over cells and \([\![\,\cdot\,]\!]\) is the jump across a face along \(\mathbf n\). The interpolation bounds \(\|\mathbf e-\Pi_h\mathbf e\|_T\lesssim h_T\|\nabla\mathbf e\|\) and \(\|\mathbf e-\Pi_h\mathbf e\|_E\lesssim h_E^{1/2}\|\nabla\mathbf e\|\), with the \(O(e^3)\) terms dropped, give

\[
\delta^2W[\mathbf e,\mathbf e]\lesssim C\,\mathcal E\,\|\nabla\mathbf e\|,
\qquad
\mathcal E^2=\sum_T h_T^2\|\mathbf F_h\|_T^2+\sum_E h_E\,\|[\![\mathsf T_h\mathbf n]\!]\|_E^2 .
\tag{10}
\]

If the second variation were coercive on admissible displacements orthogonal to relabellings, \(\delta^2W[\boldsymbol\zeta,\boldsymbol\zeta]\ge\lambda_c\|\nabla\boldsymbol\zeta\|^2\), then

\[
\|\nabla\mathbf e\|\lesssim\frac{C}{\lambda_c}\,\mathcal E,
\qquad
W(\mathbf x_h)-W(\mathbf x)\lesssim\frac{C^2}{2\lambda_c}\,\mathcal E^2 .
\tag{11}
\]

- Each cell enters with weight \(h_T\). The unweighted \(\|\mathbf F_h\|\) overweights cell-scale content by \(1/h\) relative to the error it bounds, the factor \(R/h\) of (8).
- The face jumps enter at the same order and are invisible to sampling inside the cells. A small interior residual does not bound the error unless the jumps are small too.
- Ideal MHD has no such \(\lambda_c\). It vanishes on relabellings, and with shear the continuum reaches zero at every rational surface. (11) is therefore a heuristic: \(\mathcal E\) is a residual indicator of standard form, not an error bound.

## Singular exact solutions

In 3D the parallel current obeys a magnetic differential equation. Near a rational surface \(\iota=n/m\), with \(x=\iota m-n\), Loizu et al. 2015 (Eq. 1, [doi:10.1063/1.4906888](https://doi.org/10.1063/1.4906888)) write the \((m,n)\) harmonic of the parallel current as

\[
u_{mn}(x)=\frac{h_{mn}(x)}{x}+\Delta_{mn}\,\delta(x),
\]

with a smooth \(h_{mn}\propto p'\), the Pfirsch–Schlüter part, and \(\Delta_{mn}\) the strength of the shielding sheet current driven by a resonant boundary harmonic.

Huang et al. 2022 ([doi:10.1063/5.0067898](https://doi.org/10.1063/5.0067898)) state that nested-surface solvers such as VMEC are susceptible to such sheets under resonant perturbations. Lazerson et al. 2016 ([doi:10.1063/1.4939881](https://doi.org/10.1063/1.4939881)) find VMEC's response at a rational surface to depend on radial resolution and shear.

Suppose a sheet of strength \(K\) is smeared over a width \(w\approx h\), and a fixed fraction of it is perpendicular to \(\mathbf B\). Then \(J_\perp\approx K/h\) over the width \(h\), and

\[
\|\mathbf F_h\|_{\rm band}\sim K B\,h^{-1/2},\qquad
h\,\|\mathbf F_h\|_{\rm band}\sim K B\,h^{1/2}.
\tag{12}
\]

The shielding sheet itself is parallel, and an exact singular equilibrium has \(\mathbf F=0\) as a distribution, so (12) is an upper scaling. Under it the unweighted residual grows under refinement and the weighted indicator falls.

## Codes

| code | unknown | discretisation | equations solved | stopping measure | strong residual |
|---|---|---|---|---|---|
| VMEC | \(R,Z,\lambda\) of the inverse map | Fourier in angles, radial finite differences on full and half meshes | stationarity of \(W\), preconditioned descent | preconditioned Fourier force norms `fsqr`, `fsqz`, `fsql` (weak) | surface-averaged radial balance `equif`; pointwise only afterwards, from `wout` |
| GVEC | \(R,Z,\lambda\) | radial B-splines of chosen degree, Fourier in angles | stationarity of \(W\), preconditioned descent | preconditioned coefficient norms (weak) | `quantities.py` evaluates \(\mathbf J\times\mathbf B-\nabla p\) afterwards |
| DESC, default | \(R,Z,\lambda\) | Fourier–Zernike | least squares of the radial and helical force at collocation nodes (`ForceBalance`); `Energy` objective optional | the objective | the objective itself, reported normalised |
| MILCA VMEC mode | Lagrangian map \(\mathbf x(\boldsymbol\xi)\), frozen \(\mathbf b\), wall angle \(\lambda_w\) | Lagrange triangles of degree \(k\) on the section, Fourier in \(\varphi\) | Newton on the discrete \(W\) with exact Hessian | relative gradient norm on the free unknowns (weak) | evaluated afterwards on 8×8 Gauss points per cell |
| MILCA CEMV | map \(u(R,\varphi,Z)\) into the flux disc, \(\mathbf B\) its pull-back | elements on a disc O-grid, Fourier in \(\varphi\) | Newton on the discrete \(W\) | gradient norm (weak) | as VMEC mode, plus face jumps of \(B^2/2\) |

Sources: [VMEC](vmec2000_equilibrium_source_correspondence.md), [VMEC++ stopping norms](vmecpp_native_force_energy_correspondence.md), [GVEC](gvec_equilibrium_source_correspondence.md), [GVEC discrete force](gvec_discrete_force_audit.md), [DESC](desc_equilibrium_source_correspondence.md), [MILCA](https://github.com/itpplasma/milca/blob/main/docs/flux-map.md).

In DESC's default solve, the minimised scalar weights the residual entries by grid weight and Jacobian, \(\omega_i^2\mathcal J_i^2\), so it is not a physical volume RMS. The force scale is taken from the boundary coefficients, and the solve "has no Galerkin weak form" ([DESC correspondence](desc_equilibrium_source_correspondence.md)).

**The principal split.** VMEC, GVEC and both MILCA modes make the energy (1) stationary. Their weak residual vanishes at convergence, and the strong residual is an a-posteriori check. DESC by default solves a least-squares problem for the strong residual at its nodes, so its reported residual is its objective, evaluated on or off the solve grid.

VMEC is not an exact Galerkin method. Radially it is a staggered finite-difference scheme, and its \(\lambda\) force blends two stencils and is not the gradient of the discrete energy ([VMEC++ correspondence](vmecpp_native_force_energy_correspondence.md), "Lambda: finite-stencil qualification").

Weak convergence does not bound the strong residual. A VMEC++ state with 40 poloidal modes and 129 surfaces meets VMEC++'s strict force tolerance and keeps \(\|\mathbf F\|/\|\nabla p\|=0.045\) (same correspondence, "Remaining gates").

GVEC is not principally different from VMEC. It has the same energy, the same \(R,Z,\lambda\) unknowns, the wall fixed with \(\lambda\) free on it, and a weak stopping norm. Its radial B-splines are a conforming Galerkin basis. From degree 2 they make the map \(C^1\), so \(\mathbf J_h\) has no face sheets and the cell-interior residual is the whole residual.

Both MILCA modes are Galerkin methods with \(C^0\) elements, so the face-jump term of (10) is present. VMEC mode carries no \(\lambda\) in the interior, and its wall nodes are fixed at the input boundary angle. The field-line angle enters through a relabelling of the reference disc with polar coordinates \(u+iv=\sqrt s\,e^{i\theta}\),

\[
\lambda_w=\mathrm{Re}\sum_{m\le M_w,\;|n|\le N_w}c_{mn}\,(u+iv)^m e^{inN_{fp}\varphi},
\]

with complex coefficients \(c_{mn}\) and \(N_{fp}\) field periods ([MILCA seed note](https://github.com/itpplasma/milca/blob/main/docs/ideal-seed-3d.md), there `eta`, with `angle_mpol` \(=M_w\)). On the wall \(\lambda_w\) plays the part of VMEC's \(\lambda\). \(M_w\) is a resolution parameter that VMEC and GVEC do not have.

## Assessment of the objections to DESC's residual

| objection | assessment |
|---|---|
| DESC reports the quantity it minimises | Partly founded. Its minimised cost weights nodes by grid weight and Jacobian and is not a physical norm. For a globally smooth basis a dense off-grid \(\|\mathbf F\|\) is nevertheless the complete residual of the differential equation, whatever produced the state. |
| An unweighted strong residual ranks codes unfairly | Founded. By (8) the amplification is \(R/h\) for elements and \(MR/a\) for spectral bases, and VMEC's radial differences add \(O(1)\) near the axis, whatever the geometric error. |
| A strong residual cannot converge for 3D equilibria with rational surfaces | Founded in principle for perpendicular parts of smeared sheets, with (12) as an upper scaling. Its size for weakly resonant configurations is unmeasured. |
| The residual is meaningless | Not founded. On smooth problems it converges at about order \(k-1\), and it found the two defects below. |

## Evidence from MILCA

**Smooth exact state, CEMV.** Solov'ev state, 3 toroidal planes, 2 to 32 cells along the wall of the section mesh. Relative \(L^2\) error \(\epsilon_B\) of \(\mathbf B\) and \(\eta_p\) (MILCA note, "Force-balance residual, independent of the energy"):

| degree | quantity | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|
| 2 | \(\epsilon_B\) | 2.4e-2 | 7.1e-3 | 1.9e-3 | 4.9e-4 | 1.2e-4 |
| 2 | \(\eta_p\) | 1.0e-1 | 6.4e-2 | 3.7e-2 | 2.0e-2 | 9.9e-3 |
| 4 | \(\epsilon_B\) | 2.3e-3 | 5.4e-4 | 3.1e-5 | | |
| 4 | \(\eta_p\) | 1.2e-2 | 4.2e-3 | 6.2e-4 | | |

At degree 2 the field converges at order 1.8 to 2.0, approaching \(k=2\), and the residual at order 0.6 to 1.0, approaching \(k-1=1\). At degree 4 the last step gives order 4.1 for the field and 2.8 for the residual, against \(k-1=3\).

**Wall placement, CEMV.** QA (below) at degree 4, \(\eta_B\) and RMS distance of the \(s=0.5\) surface from VMEC++ (same note, "Fourier wall sample angles"):

| wall nodes placed by | \(\eta_B\) | distance |
|---|---|---|
| arc length | 0.51 | 0.28 mm |
| input sample angles | 3.6e-3 | 0.055 mm |

**Residual without geometric error, CEMV.** Degree-2 states had \(\eta_B=0.48\) to \(0.82\), 20 to 500 times that of VMEC++ on the same points, while axis and surfaces agreed with VMEC++ to millimetres and \(|B|\) to below 1 % (same note, "Force-balance residual, independent of the energy").

**Wall-angle truncation, VMEC mode.** QA is a two-period quasi-axisymmetric stellarator with \(R\approx1\) m and \(a\approx0.17\) m (MILCA deck `benchmarks/flux-map-standard/qa`), here with prescribed \(\iota\) from 0.423 on the axis to 0.416 at the wall and zero pressure. The map has 7 toroidal modes and the Newton tolerance is \(10^{-8}\). \(n_b\) is the number of boundary nodes, giving wall cells of \(2\pi a/n_b\), 1.1 to 3.3 cm. \(\eta_B\) per band of \(s\), normalised by the volume RMS of \(\nabla(B^2/2)\), for converged runs (all runs: [bands.csv](force_residual/bands.csv)):

| \(n_b\), \(k\), \(M_w\) | s<0.1 | 0.4–0.5 | 0.7–0.8 | 0.8–0.9 | 0.9–1 |
|---|---|---|---|---|---|
| 32, 3, 4 | 7.1e-4 | 1.5e-3 | 5.0e-3 | 1.0e-2 | 3.0e-2 |
| 48, 3, 4 | 3.5e-4 | 9.9e-4 | 3.0e-3 | 4.8e-3 | 1.3e-2 |
| 64, 3, 4 | 2.2e-4 | 6.7e-4 | 1.9e-3 | 5.5e-3 | 8.1e-3 |
| 96, 3, 4 | 1.2e-4 | 2.7e-4 | 1.9e-3 | 4.9e-3 | 8.2e-3 |
| 48, 4, 4 | 3.9e-5 | 2.3e-4 | 3.2e-3 | 3.7e-3 | 4.5e-3 |
| 32, 3, 8 | 7.0e-4 | 1.4e-3 | 4.5e-3 | 1.0e-2 | 2.9e-2 |
| 48, 3, 8 | 3.5e-4 | 8.7e-4 | 1.8e-3 | 3.2e-3 | 1.2e-2 |
| 64, 3, 8 | 2.1e-4 | 5.5e-4 | 8.4e-4 | 1.5e-3 | 6.1e-3 |
| 48, 4, 8 | 3.6e-5 | 8.5e-5 | 3.0e-4 | 3.4e-4 | 5.5e-4 |

- At \(M_w=4\) the bands outside \(s=0.7\) stop falling from \(n_b=48\) or 64 on.
- At \(M_w=8\) the band 0.9–1 falls at order 2.2 and 2.4 in \(n_b\) at degree 3, close to \(k-1=2\), and by a factor of 22 from degree 3 to 4.

At \(n_b=48\), degree 3, the outer bands respond only to \(M_w\):

| change | band 0.8–0.9 | band 0.9–1 |
|---|---|---|
| none (\(M_w=4\)) | 4.77e-3 | 1.299e-2 |
| \(M_w=8\) | 3.19e-3 | 1.227e-2 |
| \(M_w=16\) | 3.20e-3 | 1.228e-2 |
| 11 toroidal modes in map and \(\lambda_w\) | 4.77e-3 | 1.299e-2 |
| Newton tolerance \(10^{-11}\) | 4.77e-3 | 1.299e-2 |

Raising \(\iota\) by 0.002, which removes the surface \(\iota=10/24\) near \(s=0.85\), changes the band 0.9–1 at \(n_b=96\) from 8.22e-3 to 8.15e-3 (MILCA note, "Wall layer of the Lagrangian map in VMEC mode").

Surfaces at fixed \(s\) and \(|B|\) on them, RMS over 64 planes of one period, against the run \(n_b=48\), \(k=4\), \(M_w=8\) ([edge_convergence.py](force_residual/edge_convergence.py)):

| \(n_b\), \(k\), \(M_w\) | distance \(s=0.75\) (µm) | distance \(s=0.9\) (µm) | distance \(s=0.97\) (µm) | \(\delta|B|/|B|\), \(s=0.97\) |
|---|---|---|---|---|
| 48, 3, 8 | 4.6 | 2.7 | 0.86 | 9.5e-6 |
| 64, 3, 8 | 1.2 | 0.64 | 0.17 | 7.6e-7 |
| 96, 3, 4 | 4.9 | 11.7 | 6.4 | 6.7e-6 |
| 48, 4, 4 | 4.1 | 11.3 | 6.4 | 5.7e-6 |

The two \(M_w=4\) runs are 0.48 µm apart at \(s=0.9\). They share an error of 11 µm there, 18 times the distance of the \(M_w=8\) run at \(n_b=64\). Refinement in \(n_b\) and \(k\) at fixed \(M_w\) cannot show this error, while the residual of the outer bands does.

Energies in T² m³ (\(\mu_0=1\)):

| \(n_b\), \(k\), \(M_w\) | \(W\) |
|---|---|
| 32, 3, 4 | 0.28179376204 |
| 48, 3, 4 | 0.28179365999 |
| 64, 3, 4 | 0.28179364279 |
| 96, 3, 4 | 0.28179363640 |
| 48, 4, 4 | 0.28179363483 |
| 48, 3, 8 | 0.28179365997 |
| 48, 4, 8 | 0.28179363482 |

- \(M_w=4\to8\) lowers \(W\) by \(1.8\times10^{-11}\) at \(n_b=48\), \(k=3\), against a discretisation error of \(2.5\times10^{-8}\) there.
- Against the degree-4 value, the degree-3 energy error falls at order 4.0 on each step from \(n_b=32\) to 96, not \(2k=6\). This is consistent with (7a).

Mechanism: \(W\) does not penalise tangential sliding of the labels at the wall, and the wall nodes are fixed. The part of the boundary field-line angle above \(M_w\) therefore has no smooth representation. The minimiser puts it into a shear layer one cell wide at the wall, which carries a perpendicular sheet current. Its energy scales with the layer volume, while its band residual need not fall under refinement.

## Recommended measures

- Iteration convergence: the weak residual, each code's own stopping norm. A run at its step limit is not admitted.
- Discretisation error: refinement in every resolution parameter, including those that set a constraint such as \(M_w\), with observed orders. Quantities: energy, axis, surfaces at fixed \(s\), \(\iota\), the vector \(\mathbf B\) on surfaces, and the distance to an independent code at its finest converged level.
- Residual per band of \(s\), with its normalisation stated and the band nearest the wall shown separately. A band whose residual stalls or grows under refinement is a defect to be explained, not noise.
- A-posteriori indicator: \(\mathcal E\) of (10), cell residuals weighted by \(h_T\) plus face jumps.
- No fixed threshold on the unweighted \(\eta_B\), and no ranking of codes with different bases by it.

## Open

- \(\mathcal E\) of (10) is not implemented in MILCA. CEMV reports the jumps of \(B^2/2\) but not the cell weighting.
- The size of the singular-current effect (12) is unmeasured for any stellarator case.
- The wall term (7a) as cause of the energy order 4 is not confirmed. The discrete volume to 12 digits would test it.
- MILCA VMEC mode stops at the 400-step Newton limit for \(n_b=64\), \(k=4\) and for \(n_b=128\), \(k=3\), and folds the map at \(n_b=96\), \(k=3\), \(M_w=8\).
