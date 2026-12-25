#!/usr/bin/env python3
"""Rotating-convection experiments for the liquid outer core with MagIC.

The mantle is so sluggish that, seen from the core, it imposes the *heat flux*
at the core-mantle boundary (CMB).  We therefore run rotating Boussinesq shell
convection with a fixed flux at the outer boundary (optionally with a
mantle-like Y22 flux heterogeneity) and a fixed temperature at the inner
boundary, and ask how laterally uniform the fluid keeps the CMB temperature.

usage: run_core.py <workdir> <magic.exe> name ra ek lmax nr dt nsteps [q22] [restart_from_run]
"""
import sys, os, subprocess

NML = """&grid
 n_r_max     ={nr},
 n_cheb_max  ={ncheb},
 l_max       ={lmax},
 m_max       ={lmax},
 minc        =1,
/
&control
 mode        =1,
 tag         ="{name}",
 n_time_steps={nsteps},
 courfac     =2.5D0,
 alffac      =1.0D0,
 dtmax       ={dt},
 alpha       =0.6D0,
 runHours    =3,
 runMinutes  =00,
/
&phys_param
 ra          ={ra},
 ek          ={ek},
 pr          =1.0D0,
 prmag       =5.0D0,
 radratio    =0.35D0,
 ktops       =2,
 kbots       =1,
 ktopv       =2,
 kbotv       =2,
 s_top       ={s_top},
/
&start_field
 l_start_file={lstart},
 start_file  ="{start}",
 init_s1     =0404,
 amp_s1      =0.1,
/
&output_control
 n_log_step  =50,
 n_graphs    =6,
 n_rsts      =1,
 n_stores    =0,
 runid       ="core flux experiment",
/
&mantle
 nRotMa      =0
/
&inner_core
 sigma_ratio =0.d0,
 nRotIC      =0,
/
"""

def main():
    work, exe, name, ra, ek, lmax, nr, dt, nsteps = sys.argv[1:10]
    q22 = float(sys.argv[10]) if len(sys.argv) > 10 else 0.0
    s_top = "0 0 -1.0d0 0.0d0"
    if q22 != 0.0:
        s_top += f" 2 2 {q22:.4f}d0 0.0d0"
    prev = sys.argv[11] if len(sys.argv) > 11 else None
    lstart, start = (".true.", f"../{prev}/checkpoint_end.{prev}") if prev else (".false.", "None")
    d = os.path.join(work, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "input.nml"), "w") as f:
        f.write(NML.format(name=name, ra=ra, ek=ek, lmax=lmax, nr=nr, ncheb=int(nr) - 2,
                           dt=dt, nsteps=nsteps, s_top=s_top, lstart=lstart, start=start))
    with open(os.path.join(d, "run.log"), "w") as log:
        subprocess.run(["mpirun", "--allow-run-as-root", "-np", "1", exe, "input.nml"],
                       cwd=d, stdout=log, stderr=subprocess.STDOUT, check=True)

if __name__ == "__main__":
    main()
