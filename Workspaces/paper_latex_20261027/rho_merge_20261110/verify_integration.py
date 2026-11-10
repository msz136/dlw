"""Independent affine-variable and finite-lattice checks for the merge."""
from pathlib import Path
import sympy as s
import json

x,t,h,a=s.symbols('x t h a', nonzero=True)
u=s.Function('u')(x,t);rho=s.Function('rho')(x,t)
w=h*(1-rho)
old_rate=s.diff(w,x,2)-s.diff((u+2*a)*w-h*u,x)
new_rate=s.diff(rho,x,2)-s.diff((u+2*a)*rho,x)
checks={
 'density_evolution':s.simplify(old_rate+h*new_rate)==0,
 'flux_differs_only_by_constant':s.simplify(w*w/2-h*w-h*h*rho*rho/2)==-h*h/2,
}
rn,rnext,fn,fnext,dt=s.symbols('rn rnext fn fnext dt')
residual_rho=rnext-rn-dt*(fn+fnext)/2
residual_w=h*(1-rnext)-h*(1-rn)-dt*(-h*fn-h*fnext)/2
checks['CN_residual_scaling']=s.expand(residual_w+h*residual_rho)==0
checks['scaled_implementation_field']=s.expand(4*w/h-4*(1-rho))==0
vel=s.symbols('velocity')
checks['mapped_mesh_rate']=s.simplify(old_rate+vel*s.diff(w,x)+h*(new_rate+vel*s.diff(rho,x)))==0
r0=s.symbols('rho0');d=s.symbols('d1:9')
r=r0
for k in range(1,9):
 r=2+d[k-1]/2-r
 explicit=1+(-1)**k*(r0-1)+sum((-1)**(k-j)*d[j-1]/2 for j in range(1,k+1))
 checks['finite_reconstruction_'+str(k)]=s.expand(r-explicit)==0
print(json.dumps(checks,indent=2))
Path(__file__).with_name('integration_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
assert all(checks.values())
