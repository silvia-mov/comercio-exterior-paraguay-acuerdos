"""Arregla las descripciones de la DNIT: letras dañadas (figuran como ¿) y palabras pegadas. Es automático: pueden quedar errores."""
import pandas as pd,re
from wordfreq import top_n_list,word_frequency
from collections import defaultdict
VOC=defaultdict(list)
for w in top_n_list('es',400000):
    if re.search('[áéíóúüñ]',w): VOC[re.sub('[áéíóúüñ]','¿',w)].append(w)
ALL=defaultdict(list)
for k,v in VOC.items(): ALL[len(k)]+=v
fallo={}
MAN={'art¿culos':'artículos'}
def arregla(m):
    w=m[0];l=w.lower()
    n=l.count('¿')
    pat=re.compile(''.join('[áéíóúüñ]' if c=='¿' else re.escape(c) for c in l))
    c=[x for x in ALL[len(l)] if pat.fullmatch(x)]
    if c: return max(c,key=lambda x:word_frequency(x,'es'))
    # terminaciones productivas
    for a,b in(('ci¿n','ción'),('si¿n','sión'),('¿n','ón'),('¿tico','ático'),('¿tica','ática'),('¿ster','éster'),('¿lico','ílico'),('¿lica','ílica'),('¿rico','érico'),('¿nico','ónico'),('¿nica','ónica'),('¿cido','ácido'),('¿clico','íclico'),('¿clica','íclica'),('¿metro','ómetro'),('¿grafo','ógrafo'),('¿tomo','átomo'),('¿stato','óstato'),('¿rmico','érmico'),('¿stico','óstico'),('¿mero','ómero'),('¿ndrico','índrico'),('¿sido','ósido'),('¿ctil','áctil'),('¿ico','eico'),('¿ica','eica'),('¿adora','ñadora'),('¿ones','ñones'),('¿al','ñal'),('¿ales','ñales'),('¿ado','ñado'),('¿tere','éstere'),('¿ctrico','éctrico'),('¿ctrica','éctrica'),('¿tomo','ótomo')):
        for s in('','s','es'):
            if l.endswith(a+s) and n==1: return l[:-len(a+s)]+b+s
    fallo[l]=fallo.get(l,0)+1
    return l.replace('¿','')
def limpia(t):
    t=str(t).replace('ñ','ñ').lower();t=re.sub(r'(?<=[a-z])\?(?=[a-z])|(?<![a-z])\?(?=[a-z])','¿',t)
    t=re.sub(r'(?<![a-záéíóúüñ])¿([a-z][a-z ]*?)¿(?![a-z])',r'"\1"',t);t=re.sub(r'[a-záéíóúüñ¿]*¿[a-záéíóúüñ¿]*',arregla,t)
    t=re.sub(r'\s*-+\s*(?=[a-záéíóúñ(])',lambda m:' ' if m.start()==0 or m[0].strip()!='-' or m[0]!='-' else '-',t)
    return re.sub(r'\s+([.,;:)])',r'\1',re.sub(r'\s+',' ',t)).strip(' .:;')
def partes(r):
    cap,par,pos=(str(x or '') for x in r)
    par='' if par=='nan' or not par.strip() else par
    C=re.sub(r'^\s*CAP[IÍ¿]TULOS?\s*\d+\s*','',cap)
    s=pos[len(cap):] if pos.startswith(cap) else pos
    if par and s.strip().startswith(par.strip()): s=s.strip()[len(par.strip()):]
    head=par.split(' -')[0].strip()
    seg=[head] if head else []
    seg+=re.split(r'\s{2,}(?=\S)|\s+(?=--?\s?[A-Z(])',s)
    j=[]
    for x in seg:
        if j and re.match(r'\s*[a-záéíóú(¿]',x) and not re.match(r'\s*-',x): j[-1]+=' '+x.strip()
        else: j.append(x)
    out=[]
    for x in j:
        x=limpia(x)
        if x and (not out or x!=out[-1]) : out.append(x)
    d=[]
    for x in out:
        if x not in d or x.startswith('los demás') or x.startswith('las demás'): d.append(x)
    if len(d)>0 and (re.match('l[oa]s dem[aá]s$',d[0]) or (not par and len(d[0])<25)) and C and 'BIENES DE CAP' not in C: d=[limpia(C)]+d
    return d or [limpia(C)]
def mayus(t): return t[:1].upper()+t[1:]
from wordfreq import zipf_frequency
from functools import lru_cache
FUN={'o','y','de','la','el','los','las','para','con','sin','por','en','del','u','a','que','e','sus','su','incluso','excepto'}
Z=lambda w:zipf_frequency(w,'es')
SEP={}
NO={'desoldar','entallas','entorcidas','encargadores','equiparlas','sincronos','inferiro','barreduras','deballena','monosodio','antisolares','extrazona','asimilares','conexiones'}
import json as _j,os as _o
_C=_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'..','..','salidas','compacto','corpus.json')
UNI,BIG=(_j.load(open(_C)) if _o.path.exists(_C) else ({},{}))
@lru_cache(None)
def sep(w):
    if len(w)<6 or Z(w)>=1.2 or w in NO: return w
    b=None
    for i in range(1,len(w)):
        x,y=w[:i],w[i:]
        fx,fy=x in FUN,y in FUN
        if not((fx or len(x)>=4) and (fy or len(y)>=4)) or (fx and fy): continue
        if (len(x)==1 and x not in('o','y')) or (len(y)==1 and y not in('o','y')): continue
        if fx and len(y)<6 or fy and len(x)<6: continue
        zx,zy=Z(x),Z(y);m=min(zx if not fx else 9,zy if not fy else 9)
        g=BIG.get(x+' '+y,0)
        if m<((1.0 if g and max(UNI.get(y,0) if fx else UNI.get(x,0),0)>=5 else 2.6) if (fx or fy) else (1.5 if g>=2 else 3.0)): continue
        if not g and not((fx and UNI.get(y,0)>=2) or (fy and UNI.get(x,0)>=2)): continue
        m=(g>0,m)
        if b is None or m>b[0]: b=(m,x+' '+y)
    if b: SEP[w]=b[1];return b[1]
    return w
_l0=limpia
def limpia(t):
    t=_l0(t)
    t=re.sub(r'([a-záéíóúñü]{3,})-([a-záéíóúñü]{3,})',lambda m:m[1]+m[2] if Z(m[1]+m[2])>=2 and min(Z(m[1]),Z(m[2]))<3 else m[0],t)
    t=re.sub(r'([,;:])(?=[a-záéíóúñü(])',r'\1 ',t);t=re.sub(r'(?<=[a-záéíóúñü])\((?=[a-záéíóúñü]{3})',' (',t)
    t=re.sub(r'[a-záéíóúñü]+',lambda m:sep(m[0]),t)
    return re.sub(r'\b(l[oa]s )?demas\b',lambda m:(m[1] or '')+'demás',t)
