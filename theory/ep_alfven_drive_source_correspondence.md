# Energetic-ion drive of Alfvén eigenmodes: models of the open and benchmark codes

- Question: which model choices make the codes of the ITPA-EP TAE benchmark [K18] (A. Könies et al., Nucl. Fusion 58, 126027 (2018), doi:10.1088/1741-4326/aae4e6) differ, and what the open-source codes do in their source.
- Case: circular tokamak, R = 10 m, a = 1 m, n = 6 TAE, Maxwellian deuterons with flat T_f = 0 to 800 keV and the published density profile.
- Sources read on 2026-12-18 at the commits named below. Statements marked [K18] come from the paper, not from source.
- Symbols: F0 the fast-ion background, T_f its temperature, v_d the magnetic drift, delta s_dot and delta E_dot the radial velocity and energy change caused by the mode, P the power to the fast ions and W the mode energy (gamma = -P/(2W)), FOW/ZOW finite/zero orbit width, FLR/ZLR finite/zero Larmor radius, J0 the Bessel gyro-average.
- Relaxation term: `v_d . grad F0` of the unperturbed motion in the equation for delta f. It vanishes when F0 depends only on the constants of motion.

## The benchmark's F0

[K18, section 4.4.1]: in every participating code F0 was "a function of the flux label s rather than the toroidal momentum P_phi", and "the terms leading to a relaxation of f0 have been switched off". In a delta-f code this means F0 evaluated at the particle's position, as M3D-C1 does in source (below). NOVA-K found about half the growth rate with an F0(P_phi). With F0(s) at the position and the relaxation term dropped, the linear response along the unperturbed orbit is

```
d delta f/dt = -delta s_dot dF0/ds - delta E_dot dF0/dE,
```

with `delta s_dot` the radial velocity of the perturbation (E x B and magnetic flutter) and `delta E_dot` the energy exchange `Z e v . delta E`. A perturbative code that labels F0 by a constant of motion (the crossing surface s0, the orbit average of s, or P_phi) solves a different problem. On this case the difference is 5 to 24 % (table below).

## Codes

| code | source | F0 | relaxation term | orbit width | FLR | perturbative | in [K18] |
|---|---|---|---|---|---|---|---|
| M3D-C1 `particle.f90` | open, BSD-style | n_f, T_f at the guiding-centre position (R, Z) | dropped | drift-kinetic, full width | optional 4-point ring | no (hybrid) | no |
| M3D-C1 `particle_com.f90` | open, not in the build files | table in P_phi | none (invariant) | as above | as above | no | no |
| ALFVEX (formerly FAX) | open, MIT | F(E, mu, s) | none (ZOW) | ZOW, passing only | none | yes, gamma = -P/(2W) | no |
| FAR3d | open, MIT in the source header | fluid moments n_f(r), v_th,f(r) | not applicable | through omega_d terms | Padé | no | no (successor of TAEFL) |
| AE3D, Stellgap | open, MIT | none (ideal MHD, continuum) | - | - | - | - | AE3D for the mode only |
| ASCOT5 | open, LGPL-3.0 | full-f markers in prescribed modes | - | full or guiding-centre orbits | - | no growth rate | no |
| stella, GX, GKW, GKX | open | local Maxwellian, flux tube | absent by ordering | local | J0 or Laguerre | no | no |
| GENE, NIMROD | on application or agreement | not read | | | | | no |
| NOVA-K, CAS3D-K, VENUS, AE3D-K, CKA-EUTERPE, EUTERPE, ORB5, GYGLES, LIGKA/HAGIS, MEGA, HMGC, TAEFL | no public source found | F0(s) [K18] | off [K18] | ZOW (CAS3D-K) or FOW [K18 tables 1-2] | per [K18 table 1] | NOVA-K, CAS3D-K, VENUS, AE3D-K, CKA-EUTERPE, LIGKA yes | yes |

"No public source found": no repository under that name on GitHub, GitLab.com or gitlab.mpcdf.mpg.de on 2026-12-18. This is absence of evidence, not a licence statement.

### M3D-C1
[PrincetonUniversity/M3DC1](https://github.com/PrincetonUniversity/M3DC1) 90226c7a878270b01b40820dde85d6f5a4ac1393, `LICENSE` BSD-style (PPPL).
- Built module `unstructured/particle.f90` (`unstructured/CMakeLists.txt` L91), delta f by default (`input.f90` L1289-1290).
- F0 from `nf`, `tf` at the guiding-centre position (R, Z), L3336-3400. Maxwellian L3430-3437, slowing-down L3438-3444, table in (rho, pitch, E) L3452-3460.
- Weight equation L2149-2150: `dw/dt = -(v1 . grad F0 + dE/dt dF0/dE + dxi/dt dF0/dxi)` with `v1 = dxdt - dxdt0` (L2065), the perturbed velocity only. The relaxation term is dropped, as in [K18].
- Energy exchange `dE/dt = m v_par a_par,1 + q mu dB/dt` from the perturbed equations of motion, L2066-2069.
- FLR: `igyroaverage = 1` averages over 4 ring points, L1724-1760, default off.
- `unstructured/particle_com.f90`, not referenced by `CMakeLists.txt` or `makefile`: with `fast_ion_dist = 0` the table is indexed by P_phi (L3128-3131) and the weight is driven by `dP_phi/dt dF0/dP_phi` (L1748-1754, L1837). This is the invariant form. Both together would measure the F0(s)/F0(P_phi) factor of [K18].

### ALFVEX
[uwplasma/ALFVEX](https://github.com/uwplasma/ALFVEX) bc012a8cfa35eb1d850e76a16af8727807d59d66, MIT, `src/alfvex/drive.py`.
- Perturbative, `gamma = -P/(2W)`, L1-5. ZOW, ZLR, passing guiding centres only, L7-8 and L37.
- F(E, mu, s) with the resonance operator `Q F = dF/dE + j dF/ds/(omega Z e psi')` for the orbit's poloidal harmonic j, L19-23, L226-228. Energy exchange `Z e v_d . E` with E_par = 0, L15.
- `docs/comparisons.md` L114-119 reports its ITPA drive as 0.585 to 0.605 of the CAS3D-K ZOW curve between 82 and 191 keV, "unexplained". Its example drives a model mode, not the eigenmode, see below.

### FAR3d
[DSfusion/FAR3d](https://github.com/DSfusion/FAR3d) c76bdfefff41f5fa691677521755d11db307675e. The source header states MIT (`src/far3d.f90` L2-7); GitHub shows no licence file.
- The eigensolver `Eigensolver/main_jdqz_TAEFL_cmplx.f90` L3-9 is "the TAEFL version": FAR3d descends from the benchmark's TAEFL.
- Gyrofluid moments `nfeq(r)`, `vfova(r)`. The omega_* drive uses only the density gradient `dnfeqdr`, `src/linstart.f90` L88, L1466-1470, L1506-1512.
- Landau closure: `LcA0 = 0.5`, `LcA1 = -sqrt(pi)/2` (`src/dfault.f90` L64-67), plus fitted corrections `LcA2`, `LcA3` (`src/globals.f90` L64-67).
- Padé FLR, `src/linstart.f90` L838-870, L1508-1530. Numerical diffusion `stdifnf`, L1445-1452.

### AE3D, Stellgap, ASCOT5, flux-tube codes
- [ORNL-Fusion/AE3D](https://github.com/ORNL-Fusion/AE3D) 84129897f8af395842c83666c813fd483136d201, MIT: ideal shear-Alfvén eigenmodes, no fast-ion terms. AE3D-K is not in the repository. Its bending blocks are the subject of [AE3D#6](https://github.com/ORNL-Fusion/AE3D/issues/6).
- [ORNL-Fusion/Stellgap](https://github.com/ORNL-Fusion/Stellgap) 1c85735dcd69bb59af81c991a7da620f71d75d38, MIT: continuum only.
- [ascot4fusion/ascot5](https://github.com/ascot4fusion/ascot5) 24be846af2dd2088d39ef4eab4ae729d3cbc8e66, LGPL-3.0: prescribed modes (`src/mhd.c` L6-9), no growth rate.
- stella a321c706, GX 3865a537, GKW e8351346, GKX 9631cfba: flux tube, local Maxwellian, cannot hold the global n = 6 TAE.

## Deviations on the ITPA case

MILCA ([itpplasma/milca](https://github.com/itpplasma/milca), `docs/alfven.md`) computes the perturbative growth rate with each F0 model on one mode (65.685 kHz, no pressure in the mode equation), so the model effects can be separated:

| `T_f` [keV] | 100 | 200 | 300 | 400 | 600 | 800 |
|---|---|---|---|---|---|---|
| ZOW, F0(s) | 5.12 | 24.6 | 53.8 | 86.5 | 152 | 214 |
| FOW, F0 at the position | 8.31 | 27.1 | 36.5 | 39.3 | 37.2 | 32.7 |
| FOW, crossing label s0 | 7.91 | 25.8 | 34.4 | 36.7 | 34.2 | 29.6 |
| FOW, orbit average of s | 6.57 | 21.3 | 28.5 | 30.4 | 28.4 | 24.7 |
| FOW and ring FLR, F0 at the position | 6.14 | 18.2 | 23.1 | 23.8 | 21.2 | 17.9 |
| FOW and J0 FLR, crossing label s0 | 6.71 | 20.0 | 25.5 | 26.3 | 23.5 | 19.8 |

Growth rate gamma in 1e3 1/s.
- **Fig. 1a band.** FOW with F0 at the position lies +11 % to +1 % from the lower edge of the band [K18, fig. 1a] from 300 to 600 keV, and 7 % below that edge at 800 keV.
- **Fig. 1b band.** With the ring FLR it lies +9 % (250 keV, gamma 21.4e3 1/s) to -9 % (600 keV) from the mean of the FLR codes [K18, fig. 1b].

- **F0 label.** Labels by a constant of motion lower gamma against F0 at the position: the crossing surface s0 by 5 to 10 %, the orbit average of s by 21 to 24 % (100 to 800 keV). The NOVA-K factor of about two between F0(s) and F0(P_phi) in [K18] points the same way. The participants used F0(s), so that is the model to compare.
- **ALFVEX against MILCA on the same eigenmode.** ALFVEX 2.1.0 on its ITPA eigenmode gives 0.78 to 0.86 of MILCA's passing-orbit zero-width growth rate (100 to 400 keV). MILCA's drive on ALFVEX's mode equals that on its own to 6e-4, and the mode energies agree to 7e-4. Two model choices account for the difference:
  - **Precession.** ALFVEX's resonance `omega = |j iota - k| omega_zeta` leaves out the bounce-averaged drift precession (`drive.py` L221-224). This accounts for 10 to 11 %.
  - **Gradient weight.** ALFVEX weights the density gradient with the orbit's poloidal harmonic `j` (L226). The toroidal-momentum form uses `N/iota`. This accounts for 3 to 5 %.
  - **Aligned.** With both choices aligned the codes agree to 5e-4 at 100 keV and 1 % at 400 keV.
- **ALFVEX against CAS3D-K (0.585 to 0.605).** ALFVEX's ITPA example drives a model mode (`examples/koenies_tae_drive.py` L19-31), omits trapped orbits and the precession, and uses the `j` weight.
- **CAS3D-K against the other zero-width codes.** Its model (Könies, Mishchenko and Hatzky, AIP Conf. Proc. 1069, 133 (2008), doi:10.1063/1.3033696) averages along field lines with the bounce-averaged drift and keeps the precession. Its Lagrangian `-(M v_par^2 - mu B) xi_perp.kappa + mu B div xi_perp` is the `v_d . E` drive plus `-mu delta B_par`, which is about 2e-3 of the drive on this mode.
  - **Temperature dependence.** On the full ideal-MHD mode, which matches CAS3D's frequency to its last digit, MILCA's zero-width rate is 0.63 of the CAS3D-K curve at 52 keV and 1.27 at 346 keV. Neither the label choices, the precession, the trapped orbits nor the resolution change this dependence.
  - **The published curve.** It has a constant slope between 234 and 346 keV, so it interpolates between a few computed points. The factor 1.6 at 52 keV is open.
- **FLR.** The gyro-ring average lowers gamma by about 37 % at 400 keV, J0 by 28 % (crossing label). The ring differs from J0 through the radial variation of the mode across the Larmor radius and through ring points outside the mode.
- **Non-perturbative codes** (EUTERPE, ORB5, GYGLES, MEGA, HMGC) include the fast-ion change of the mode, which a perturbative calculation leaves out. MEGA and HMGC rates carry an added T_f-dependent numerical-damping correction [K18 section 4.4.3].
- **TAEFL/FAR3d.** The drive comes from a fitted closure and the density gradient only, so its deviation is a model property.

## Open

- No source of a participating code could be read. Their F0 and relaxation choices rest on [K18].
- [K18] states no energy for the NOVA-K factor of two.
- Running M3D-C1 with both of its F0 modules on this case would measure the label effect in an independent code.
