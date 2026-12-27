"""Unified forensic linguistics toolkit. Techniques mapped to catalogued repos:
Burrows Delta (faststylometry/idiolect/Stylomonster/bitig), LR verification
(LambdaG/idiolect heuristic), Zeta, rolling stylometry, chain of custody,
cross-lingual profile, char n-grams. Requires numpy, scipy."""
import re,json,hashlib
from collections import Counter
from datetime import datetime,timezone
import numpy as np
from scipy import stats
def tokenize(t): return re.findall(r"\b[\w']+\b",t.lower())
FUNCTION_WORDS="the of and a to in is was that it for as with be by on not he this are but from or have an they which one you were her all she there would their we him been has when who will more no if out so said what".split()
def extract_stylometric_features(text):
    toks=tokenize(text); sents=[s for s in re.split(r"[.!?]+",text) if s.strip()]
    n=len(toks) or 1; f={"type_token_ratio":len(set(toks))/n,
      "avg_word_len":float(np.mean([len(w) for w in toks] or [0])),
      "avg_sent_len":float(np.mean([len(tokenize(s)) for s in sents] or [0]))}
    for fw in FUNCTION_WORDS: f[f"fw_{fw}"]=toks.count(fw)/n
    return f
def _vecs(texts,vocab):
    out=[]
    for t in texts:
        c=Counter(tokenize(t)); n=sum(c.values()) or 1
        out.append([c.get(w,0)/n for w in vocab])
    return np.asarray(out,float)
def burrows_delta(train,authors,questioned,n_features=100):
    freq=Counter()
    for t in train: freq.update(tokenize(t))
    vocab=[w for w,_ in freq.most_common(n_features)]
    v=_vecs(train,vocab); m,s=v.mean(0),v.std(0); s[s==0]=1
    z=(v-m)/s; q=(_vecs([questioned],vocab)[0]-m)/s
    return {a:float(np.mean(np.abs(q-z[[i for i,x in enumerate(authors) if x==a]].mean(0)))) for a in set(authors)}
def interpret_lr(lr):
    return ("very strong support for DIFFERENT author" if lr<0.01 else
      "strong support for DIFFERENT author" if lr<0.1 else
      "moderate support for DIFFERENT author" if lr<1 else
      "moderate support for SAME author" if lr<10 else
      "strong support for SAME author" if lr<100 else "very strong support for SAME author")
def authorship_verification_lr(a,b,cal,n_features=100):
    texts=[a,b]+list(cal); freq=Counter()
    for t in texts: freq.update(tokenize(t))
    vocab=[w for w,_ in freq.most_common(n_features)]
    v=_vecs(texts,vocab); m,s=v.mean(0),v.std(0); s[s==0]=1; z=(v-m)/s
    dab=float(np.mean(np.abs(z[0]-z[1])))
    h0=np.array([np.mean(np.abs(z[i]-z[j])) for i in range(2,len(z)) for j in range(i+1,len(z))])
    lr=float(stats.norm.pdf(dab,h0.mean()*0.5,h0.std()*0.5+1e-10)/(stats.norm.pdf(dab,h0.mean(),h0.std()+1e-10)+1e-10))
    return {"delta":dab,"lr":lr,"log10_lr":float(np.log10(max(lr,1e-12))),"interpretation":interpret_lr(lr),
      "note":"H1 heuristic; use LambdaG/idiolect for calibrated forensic LRs."}
def zeta_verification(known,other,questioned,n_items=100):
    ca,co,cq=Counter(tokenize(known)),Counter(tokenize(other)),Counter(tokenize(questioned))
    na,no,nq=sum(ca.values()) or 1,sum(co.values()) or 1,sum(cq.values()) or 1
    A=sorted([w for w in set(ca)|set(co) if ca.get(w,0)/na>co.get(w,0)/no*1.5],key=lambda w:-ca.get(w,0)/na)[:n_items]
    O=sorted([w for w in set(ca)|set(co) if co.get(w,0)/no>ca.get(w,0)/na*1.5],key=lambda w:-co.get(w,0)/no)[:n_items]
    pa=sum(cq.get(w,0) for w in A)/nq; po=sum(cq.get(w,0) for w in O)/nq
    return {"zeta_score":float(pa-po),"interpretation":"same author" if pa>po else "different author"}
def rolling_stylometry(text,window_size=200,step=100):
    toks=tokenize(text); wins=[" ".join(toks[i:i+window_size]) for i in range(0,max(len(toks)-window_size+1,0),step)]
    if len(wins)<2: return {"n_windows":len(wins),"max_shift":0.0}
    shifts=[]
    for i in range(len(wins)-1):
        c1,c2=Counter(tokenize(wins[i])),Counter(tokenize(wins[i+1])); voc=set(c1)|set(c2)
        shifts.append(float(np.mean(np.abs(np.array([c1.get(w,0)/(sum(c1.values()) or 1) for w in voc])-np.array([c2.get(w,0)/(sum(c2.values()) or 1) for w in voc])))))
    return {"n_windows":len(wins),"mean_shift":float(np.mean(shifts)),"max_shift":float(np.max(shifts))}
def cross_lingual_profile(text):
    toks=tokenize(text); nc=len(text) or 1
    return {"avg_word_len":float(np.mean([len(t) for t in toks] or [0])),
      "punct_density":sum(1 for c in text if not c.isalnum() and not c.isspace())/nc,"token_count":len(toks)}
def chain_of_custody(text,case_id=None):
    return {"case_id":case_id or f"case_{datetime.now(timezone.utc):%Y%m%d_%H%M%S}",
      "timestamp_utc":datetime.now(timezone.utc).isoformat(),
      "text_sha256":hashlib.sha256(text.encode()).hexdigest(),"text_tokens":len(tokenize(text)),"tool_version":"0.1.0"}
if __name__=="__main__":
    corpus={"A":["The quick brown fox jumps over the lazy dog. Simple test sentence here."],
      "C":["The theoretical framework posits a fundamental relationship between linguistic variables.",
           "Furthermore, qualitative analysis reveals nuanced patterns warranting investigation."]}
    q="The hypothesis requires rigorous empirical validation via systematic methodology."
    train=[t for ts in corpus.values() for t in ts]; auth=[a for a,ts in corpus.items() for _ in ts]
    print(json.dumps(chain_of_custody(q,"DEMO-2026-001"),indent=2))
    print("Delta:",burrows_delta(train,auth,q))
    print("Zeta:",zeta_verification(corpus["C"][0],corpus["A"][0],q))
    print("Profile:",cross_lingual_profile(q))
