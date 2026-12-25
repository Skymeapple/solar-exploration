"""E3 (time domain): coupled-line crosstalk in ngspice from the field-solved L and C matrices."""
import numpy as np

from pcbsim.tools import ngspice, workdir, write_csv

from .em_lines import coupling_coeffs

LENGTH, TRISE, VSTEP = 50e-3, 100e-12, 1.0


def spice_coupled(name, L, C, length=LENGTH, trise=TRISE):
    """Aggressor driven by a ramp through Z0; all four ends terminated in Z0. Returns waveforms."""
    d = workdir(name)
    z0 = np.sqrt(L[0, 0] / C[0, 0])
    # Exact model of a symmetric lossless pair: even and odd modes are two independent ideal
    # lines. (ngspice's CPL model fails when the modal velocities coincide, as in stripline.)
    ze = np.sqrt((L[0, 0] + L[0, 1]) / (C[0, 0] + C[0, 1]))
    zo = np.sqrt((L[0, 0] - L[0, 1]) / (C[0, 0] - C[0, 1]))
    te = length * np.sqrt((L[0, 0] + L[0, 1]) * (C[0, 0] + C[0, 1]))
    to = length * np.sqrt((L[0, 0] - L[0, 1]) * (C[0, 0] - C[0, 1]))

    def end(tag, a, v):
        return f"""Ee{tag} e{tag}s 0 vol='(v({a})+v({v}))/2'
Vse{tag} e{tag}s e{tag} 0
Eo{tag} o{tag}s 0 vol='(v({a})-v({v}))/2'
Vso{tag} o{tag}s o{tag} 0
Fa{tag}e {a} 0 Vse{tag} 1
Fa{tag}o {a} 0 Vso{tag} 1
Fv{tag}e {v} 0 Vse{tag} 1
Fv{tag}o {v} 0 Vso{tag} -1
"""
    net = f"""* symmetric coupled pair as even/odd modal lines, matrices from the 2-D field solver
V1 src 0 PWL(0 0 50p 0 {50e-12 + trise:.6e} {VSTEP})
Rs src a_near {z0:.6f}
Rvn v_near 0 {z0:.6f}
Rla a_far 0 {z0:.6f}
Rlv v_far 0 {z0:.6f}
{end("n", "a_near", "v_near")}{end("f", "a_far", "v_far")}Teven en 0 ef 0 Z0={ze:.6f} TD={te:.6e}
Todd on 0 of 0 Z0={zo:.6f} TD={to:.6e}
.tran 0.5p 1.6n 0 0.5p
.control
run
wrdata w.txt v(a_near) v(v_near) v(v_far) v(a_far)
.endc
.end
"""
    (d / "xt.cir").write_text(net)
    ngspice("xt.cir", d)
    a = np.loadtxt(d / "w.txt")
    return dict(t=a[:, 0], a_near=a[:, 1], v_near=a[:, 3], v_far=a[:, 5], a_far=a[:, 7], z0=z0)


def e3_crosstalk_time(chk, data):
    """Principle: NEXT saturates at K_b * V and lasts two line delays; FEXT is a pulse of height
    K_f * length / t_rise * V, negative on microstrip and absent on stripline."""
    rows, waves = [], {}
    vin = VSTEP / 2
    for (kind, sw), (L, C) in data.items():
        kb, kf, _, _ = coupling_coeffs(L, C)
        w = spice_coupled(f"e3_spice_{kind}_{sw:g}", L, C)
        td = LENGTH * np.sqrt(L[0, 0] * C[0, 0])
        plateau = w["v_near"][(w["t"] > 50e-12 + TRISE + 0.2 * td) & (w["t"] < 50e-12 + 1.6 * td)].mean()
        fext = w["v_far"][np.argmax(abs(w["v_far"]))]
        rows.append((kind, sw, kb * vin * 1e3, plateau * 1e3, kf * LENGTH / TRISE * vin * 1e3, fext * 1e3, td * 1e12))
        waves[(kind, sw)] = w
    ms = [r for r in rows if r[0] == "microstrip"]
    sl = [r for r in rows if r[0] == "stripline"]
    chk.below("E3", "NEXT plateau, ngspice vs K_b*V (all cases)", max(abs(r[3] / r[2] - 1) for r in rows), 0.05)
    chk.below("E3", "microstrip FEXT peak, ngspice vs K_f*len/tr*V (s>=2w)",
              max(abs(r[5] / r[4] - 1) for r in ms if r[1] >= 2), 0.10)
    chk.below("E3", "stripline FEXT peak / NEXT plateau", max(abs(r[5] / r[3]) for r in sl), 0.02)
    write_csv("em_crosstalk_time.csv", ["kind", "s_over_w", "NEXT_theory_mV", "NEXT_spice_mV", "FEXT_theory_mV",
                                       "FEXT_spice_mV", "delay_ps"], rows)
    w = waves[("microstrip", 2.0)]
    s = waves[("stripline", 2.0)]
    write_csv("em_crosstalk_waveforms.csv", ["t_ns", "ms_aggr_near", "ms_victim_near", "ms_victim_far",
                                            "sl_victim_near", "sl_victim_far"],
              [(float(t * 1e9), float(a), float(b), float(c), float(np.interp(t, s["t"], s["v_near"])),
                float(np.interp(t, s["t"], s["v_far"])))
               for t, a, b, c in zip(w["t"][::4], w["a_near"][::4], w["v_near"][::4], w["v_far"][::4])])
    return rows, waves
