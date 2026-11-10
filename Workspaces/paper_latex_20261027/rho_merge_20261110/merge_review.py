from pathlib import Path
import re, subprocess, sys, json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parent/'rho_main_20261108'))
from html_math import dehydrate

def resolve(source):
    def select(m):
        # Preserve the restrained local interpretation of the mesh experiment.
        return m[1] if 'To show where this reduction takes place' in m[1] else m[2]
    return re.sub(r'<<<<<<<[^\n]*\n(.*?)=======\n(.*?)>>>>>>>[^\n]*\n',select,source,flags=re.S)

tex=resolve((HERE/'conflicted.tex').read_text(encoding='utf8'))
plain=resolve((HERE/'conflicted.html').read_text(encoding='utf8'))

# Retain the one-line physical definitions and established equation alignment.
local=(HERE/'before/pdf/dlw/main.tex').read_text(encoding='utf8')
def block(source,tag):
    return re.search(r'\\paperdisplay\{((?:(?!\\paperdisplay).)*?)\}\{\\tag\{'+tag+r'\}\}',source,re.S)
for tag in ['47','48']:
    old=block(local,tag)
    new=block(tex,tag)
    tex=tex[:new.start()]+old[0]+tex[new.end():]
    pat=r'\\\[(?:(?!\\\]).)*?\\tag\{'+tag+r'\}(?:(?!\\\]).)*?\\\]'
    plain,n=re.subn(pat,lambda m:r'\['+old[1]+r'\tag{'+tag+r'}\]',plain,flags=re.S)
    assert n==1

# Use the existing display wrapper rather than a special equation environment.
tex,n=re.subn(r'\\begin\{equation\*\}\s*((?:(?!\\end\{equation\*\}).)*?)\\tag\{49\}\s*\\end\{equation\*\}',lambda m:r'\paperdisplay{'+m[1].strip()+r'}{\tag{49}}',tex,flags=re.S)
assert n==1

general=r'''Equivalently, iteration of (50) gives the explicit reconstruction

\[\rho_k=1+(-1)^k(\rho_0-1)
+\frac12\sum_{j=1}^{k}(-1)^{k-j}\bigl(\Delta_hu_j-v_j\bigr),
\qquad k=1,\ldots,N.\]

The alternating term records the dependence on the lower trace. During evolution, this trace is taken consistently with (53); for the \(\tau\)-function solutions it is inherited from the same construction. Appendix B gives the reconstruction used in the computations.'''
end=tex.index(r'\subsection{Darboux–Lax representations}')
tex=tex[:end].rstrip()+'\n\n'+general+'\n\n'+tex[end:]
start=plain.index('<section id="section-3.2"')
end=plain.index('</section>',start)
paras=general.split('\n\n')
addition='\n'.join('<div class="equation">'+p+'</div>' if p.startswith(r'\[') else '<p>'+p+'</p>' for p in paras)
plain=plain[:end]+addition+'\n'+plain[end:]

changes=[
('Next subtract the first equation of (51) from the second. The difference of the squared terms is',
 'Subtracting the first equation of (51) from the second gives a difference of squared terms equal to'),
('with the compatible lower trace in (50).','with the compatible lower trace specified alongside (50).'),
(r'For Centered-SD, the second update advances \(\omega=h(1-\rho)\), and the physical field is recovered as',
 r'For Centered-SD, the second update advances \(\rho\), and the physical field is recovered as'),
]
for old,new in changes:
    if new in tex and new in plain and old not in tex and old not in plain:continue
    assert old in tex and old in plain,old
    tex=tex.replace(old,new);plain=plain.replace(old,new)

old='The same differentiated relation supplies '+r'\(\dot v\)'+' when measuring the initial spatial error.'
note=r' In the computations, the auxiliary variable is stored as \(\omega_k=h(1-\rho_k)\), with \(4\omega_k/h=4(1-\rho_k)\) used in the implicit iteration. The density equations above are the same semi-discrete system under this affine change of variables.'
assert old in tex and old in plain
tex=tex.replace(old,old+note);plain=plain.replace(old,old+note)

# Reuse original KaTeX markup wherever possible; render only changed formulas.
cache={}
for p in [HERE/'before/dlw-paper.html',HERE/'cloud_dlw-paper.html']:
    _,c=dehydrate(p.read_text(encoding='utf8'));cache.update(c)
jobs=[]
def hydrate(m):
    if m[0] in cache:return cache[m[0]]
    jobs.append({'tex':m[2] if m[2] is not None else m[1],'display':m[2] is not None})
    return '<!--MERGE-MATH-'+str(len(jobs)-1)+'-->'
html=re.sub(r'\\\((.*?)\\\)|(?<!\\)\\\[(.*?)\\\]',hydrate,plain,flags=re.S)
js="const fs=require('fs'),k=require(process.argv[1]);process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(x=>k.renderToString(x.tex,{displayMode:x.display,throwOnError:true}))));"
rendered=json.loads(subprocess.run(['node','-e',js,str(ROOT/'Workspaces/gsg_project/dlw_report/_assets/package/dist/katex.js')],input=json.dumps(jobs),text=True,capture_output=True,encoding='utf8',check=True).stdout)
html=re.sub(r'<!--MERGE-MATH-(\d+)-->',lambda m:rendered[int(m[1])],html)
assert '<<<<<<<' not in tex+html
(ROOT/'pdf/dlw/main.tex').write_text(tex,encoding='utf8')
(ROOT/'dlw-paper.html').write_text(html,encoding='utf8')
(HERE/'merged_plain.html').write_text(plain,encoding='utf8')
print('Resolved manuscript overlaps and restored local general formula; rendered',len(jobs),'formulas.')
