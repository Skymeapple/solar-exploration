"""Write the orbits for the browser, as base64 in a script: float32 x,y,z,vx,vy,vz,pigment per grain, at the whale instant."""
import base64, numpy as np
z = np.load("build/dust.npz"); m = min(len(z["k"]), 110_000)
b = np.c_[z["S"][:m], z["k"][:m]].astype("<f4").tobytes()
open("web/dust.js", "w").write('window.DUST="'+base64.b64encode(b).decode()+'"'); print(m)
