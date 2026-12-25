#!/usr/bin/env python3
"""Generate ASPECT input files for the core-heat -> plate-regime experiment.

Rheology and box are those of the Tosi et al. (2015) viscoplastic benchmark,
case 4/5 (Ra_surface = 100, d_eta_T = 1e5, d_eta_z = 10, eta* = 1e-3), which
is verified separately.  On top of that we vary what the core supplies:

  core = "T<value>"  isothermal CMB at nondimensional temperature <value>
                     (a vigorously convecting liquid core keeps the CMB isothermal)
  core = "ins"       insulating CMB (no core heat at all)

plus a uniform internal heating rate H and the plastic yield stress sigma_y.

usage: make_cases.py <outdir> <refinement> <end_time> core=T1.0,ins H=3 sy=1,2,4 [ic=hot|cold]
"""
import sys, os

TEMPLATE = """include Tosi_base.prm
set Additional shared libraries = ./libtosi_benchmark.so
set Output directory            = {name}
set End time                    = {tend}
set CFL number                  = 1.0
set Maximum time step            = 1e-3

subsection Boundary temperature model
  set Fixed temperature boundary indicators = {fixedT}
  set List of model names = box
  subsection Box
    set Bottom temperature = {Tb}
    set Top temperature    = 0
  end
end

subsection Initial temperature model
  set List of model names = function
  subsection Function
    set Variable names      = x,z
    set Function constants  = A=0.01, Tb={Tb}
    set Function expression = {ic}
  end
end

subsection Heating model
  set List of model names = constant heating
  subsection Constant heating
    set Radiogenic heating rate = {H}
  end
end

subsection Material model
  subsection Tosi benchmark
    set Pressure viscosity parameter = 10
    set Yield stress                 = {sy}
    set Nonlinear viscosity constant = 1e-3
    set Initial viscosity            = 0.115
  end
end

subsection Mesh refinement
  set Initial global refinement = {ref}
end

subsection Postprocess
  set List of postprocessors = velocity statistics, temperature statistics, heat flux statistics, visualization, TosiPostprocessor, depth average, velocity boundary statistics
  subsection Visualization
    set Time between graphical output = {tvis}
  end
  subsection Depth average
    set Time between graphical output = {tvis}
    set Number of zones = 32
    set Output format = txt
  end
end
"""

def main():
    outdir, ref, tend = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    kv = dict(a.split("=") for a in sys.argv[4:])
    ic_kind = kv.get("ic", "hot")
    names = []
    for core in kv["core"].split(","):
        for H in kv["H"].split(","):
            for sy in kv["sy"].split(","):
                if core == "ins":
                    Tb, fixedT = 1.0, "top"
                else:
                    Tb, fixedT = float(core[1:]), "bottom, top"
                if ic_kind == "hot":      # conductive profile + perturbation (Tosi et al.)
                    ic = "Tb*(1.0-z) + A*cos(pi*x)*sin(pi*z)"
                else:                     # cold, thick lid: start biased toward a stagnant lid
                    ic = "Tb*min(1.0,3.0*(1.0-z))*0.6 + A*cos(pi*x)*sin(pi*z)"
                name = f"{core}_H{H}_sy{sy}_r{ref}" + ("" if ic_kind == "hot" else "_cold")
                with open(os.path.join(outdir, name + ".prm"), "w") as f:
                    f.write(TEMPLATE.format(name=name, tend=tend, fixedT=fixedT, Tb=Tb, ic=ic,
                                            H=H, sy=sy, ref=ref, tvis=tend / 4))
                names.append(name)
    print("\n".join(names))

if __name__ == "__main__":
    main()
