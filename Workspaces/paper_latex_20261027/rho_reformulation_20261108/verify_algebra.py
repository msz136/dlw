import sympy as s
u,um,r,rm,h,a=s.symbols('u um rho rhom h a', nonzero=True)
R=(u-h*(1-r))/2
Q=(u+h*(1-r))/2
D=(u-um)/h
Dr=(r-rm)/h
v=D+4-2*(r+rm)
A=(u+um)/2+2*a
checks={
 'sum of normalized quadratic and linear terms': R**2+Q**2+(2*a+h)*R+(2*a-h)*Q-(u**2/2+2*a*u+h**2*(r**2-1)/2),
 'difference of squared terms': Q**2-R**2-u*h*(1-r),
 'difference of linear terms': (2*a-h)*Q-(2*a+h)*R-(2*a*h*(1-r)-h*u),
 'first nonlinear flux': ((u*u-um*um)/2+2*a*(u-um)+h*h*(r*r-rm*rm)/2)/h - (A*D+h*h/4*(4-v+D)*Dr),
 'adjacent density products':2*((u+2*a)*r+(um+2*a)*rm)-(A*(4-v+D)+h*h*D*Dr),
 'second nonlinear flux': ((u*u-um*um)/2+2*a*(u-um)+h*h*(r*r-rm*rm)/2)/h - 2*((u+2*a)*r+(um+2*a)*rm) -(A*(v-4)+h*h/4*(4-v-3*D)*Dr),
 'compact minus original flux plus constant': A*(v-4)-(A*v-2*(u+um))+8*a,
}
F,Fm,G,Gm,Gmm=s.symbols('F Fm G Gm Gmm')
uk=2*F-G-Gm; ukm=2*Fm-Gm-Gmm
vk=(2*(F-Fm)+G-Gmm)/h
rk=1-(G-Gm)/h; rkm=1-(Gm-Gmm)/h
checks['field sum cancellation']=vk+(uk-ukm)/h-4*(F-Fm)/h
checks['density reconstruction']=vk-(uk-ukm)/h-(4-2*(rk+rkm))
x,t=s.symbols('x t'); uf=s.Function('u')(x,t); rf=s.Function('rho')(x,t)
checks['density source cancellation']=s.diff((uf+2*a)*(1-rf),x)-s.diff(uf,x)+s.diff((uf+2*a)*rf,x)
for name,expr in checks.items():
 ans=s.simplify(expr)
 print(name, ':', ans)
 assert ans==0
print('PASS: all 10 identities are exact')
