# Preregistration, iteration 4: lightest extra matter that unifies the gauge couplings

Frozen before the generator and arbiters were written.

## Model
One-loop running, desert except for the extra multiplets, all superheavy fields degenerate at M_G. For i = 1, 2, 3
(SU(5)-normalized), with x = ln(M_G/M_Z)/2pi and t_k = ln(M_G/m_k)/2pi:

    1/alpha_i(M_Z) - b_i x - sum_k (Delta b_i)_k t_k = 1/alpha_G ,   b = (41/10, -19/6, -7)

This is linear in (x, t, 1/alpha_G), so existence of masses is an exact rational linear program.

## Inputs, frozen (3 sigma boxes, M_Z = 91.188 GeV)
1/alpha-hat(M_Z) = 127.930(8) from PDG 2025 (the 2026 review no longer prints it); sin^2 theta-hat = 0.23122(6) and
alpha_s = 0.1180(9) from PDG 2026. Boxes:
1/alpha_1 = (3/5)(1-s)/alpha, 1/alpha_2 = s/alpha, 1/alpha_3 = 1/alpha_s, each between its extreme corners.
- M_G >= 5e15 GeV, the proton-decay criterion of arXiv:1409.0805: x >= 5.034912. Variant 1e16: x >= 5.145230.
- M_G <= 1.22e19 GeV: x <= 6.276283. Extra masses between 1 TeV and M_G: 0 <= t <= x - 0.381149. 1/alpha_G >= 1.

## Extra matter
Scalars, and fermions that are vector-like (or Majorana for real irreps), so no anomaly and no weak-scale mass.
Hypercharges such that no free particle has fractional charge (irreps of the Standard Model group modulo Z6).
Cost = on-shell real degrees of freedom: for an irrep of dimension d, complex scalar 2d, real scalar d, vector-like
fermion 4d, Majorana fermion 2d. Gauge bosons, gauge singlets and chiral extra families are out of scope.

- **Card U1:** all irreps of SU(3) x SU(2) x U(1), any size and any allowed hypercharge.
- **Card U2:** only irreps occurring in the 5, 10, 15 and 24 of SU(5).

## Conjectures to attack (hand-derived)
- U1: least cost 21, a Majorana colour octet (8,1,0) and a real scalar weak quintuplet (1,5,0).
- U2: least cost 25, Majorana (8,1,0) and (1,3,0) and a real scalar (1,3,0).

## Theory error
One loop is not exact, so each answer is repeated with every 1/alpha_i box widened by delta = 1/2, 1 and 3/2, standing in
for two-loop and threshold effects. A minimum that moves with delta is reported as model-dependent, not as a result.
Values for delta > 0 and for M_G >= 1e16 come from the generator and are sealed before the arbiters run.
Two-loop integration of the minimizers is a numerical tier-2 check, never a confirmation.

Yield: U1 and U2 count at most once each, and only the delta = 0 statement is called exact.
