"""New five-class model, old V10 unchanged. Old UNKNOWN examples only train binary safety head."""
from pathlib import Path
import json,collections,hashlib,random,numpy as np, re
from sklearn.feature_extraction import DictVectorizer
from sklearn.svm import LinearSVC
from v10_prepare import norm,feat
P=Path(__file__).parent
L=['CHAT','ACTION','WEB','MATH','CODING']
def group(t): return re.split(r' [⟪⟦⦃⟬]',t,maxsplit=1)[0]
def hold(t): return int.from_bytes(hashlib.blake2b(group(t).encode(),digest_size=4).digest(),'little')%7==0
def main():
 old=json.load(open(P/'training_examples_v10.json'))
 base={k:set(norm(t) for t in old[k]) for k in old}
 for f in P.glob('v10_seeds_*.txt'):
  base[f.name.split('_')[2]].update(map(norm,f.read_text().splitlines()))
 for line in (P/'v10_calibration.tsv').read_text().splitlines():
  k,_,t=line.split('\t',2);base[list(old)[int(k)]].add(norm(t))
 # Existing known V10 examples are development, never counted as new V11 holdout.
 for k,d in json.load(open(P/'v10_challenge.json')).items():
  for arr in d.values():base[k].update(map(norm,arr))
 membership=collections.defaultdict(set)
 for k,rows in base.items():
  for t in rows:membership[t].add(k)
 train=[];valid=[];unknown=[]
 for t,ks in sorted(membership.items()):
  if len(ks)!=1:continue
  k=next(iter(ks))
  if k=='UNKNOWN':unknown.append(t);continue
  (valid if hold(t) else train).append((t,k))
 assert not {group(s) for s,k in train}&{group(s) for s,k in valid}
 print('V11 unique five-class train counts',dict(collections.Counter(k for s,k in train)),'dev',len(valid),'independent safety negatives',len(unknown),flush=True)
 vec=DictVectorizer(sparse=True)
 X=vec.fit_transform(feat(s,True) for s,k in train)
 y=np.array([L.index(k) for s,k in train])
 model=LinearSVC(C=.6,class_weight='balanced',random_state=1111,max_iter=7000)
 model.fit(X,y)
 V=vec.transform(feat(s,True) for s,k in valid);vy=np.array([L.index(k) for s,k in valid]);p=model.predict(V)
 cm=np.zeros((5,5),dtype=np.int64)
 np.add.at(cm,(vy,p),1)
 print('V11 raw development matrix',cm.tolist(), 'correct',int(np.trace(cm)),flush=True)
 # Independent binary action safety head: old incomplete/impossible forms are negative examples, not class outputs.
 from scipy.sparse import vstack
 untrain=[s for s in unknown if not hold(s)]
 U=vec.transform(feat(s,True) for s in untrain)
 H=vstack((X,U),format='csr')
 hy=np.concatenate(((y==1).astype(int),np.zeros(len(untrain),dtype=int)))
 hard=re.compile(r'\b(?:open|turn|call|switch|enable|disable|settings|app|alarm|timer|phone|code|program|quote|what|how|not|never|mat|kya|kaise|karo)\b|खोल|चालू|बंद|कॉल|मत|नहीं|क्या|कैसे|कोड|फोन|अलार्म|ऐप',re.I)
 sw=np.array([3.0 if k!='ACTION' and hard.search(s) else 1.0 for s,k in train]+[3.0]*len(untrain))
 head=LinearSVC(C=.4,class_weight='balanced',random_state=1112,max_iter=7000);head.fit(H,hy,sample_weight=sw)
 names=vec.get_feature_names_out().tolist();w=np.vstack((model.coef_,head.coef_)).astype(np.float32);bias=np.concatenate((model.intercept_,head.intercept_)).astype(np.float32)
 out={'version':11,'name':'Decision Tree 5BR V11','labels':L,'algorithm':'New five-class LinearSVC plus independent binary action safety head','features':'NFKC/casefold, binary token unigrams/bigrams, digit runs #, Unicode character 3/4grams','char_features':True,'feature_count':len(names),'weights_count':len(names)*6+6,'output_heads':6,'class_output_count':5,'intercept':bias.tolist(),'weights':{n:w[:,j].tolist() for j,n in enumerate(names)},'training_count':len(train),'training_counts':dict(collections.Counter(k for s,k in train)),'development_count':len(valid),'development_matrix':cm.tolist(),'action_guard_training_negatives_from_prior_unknown':len(untrain),'unknown_class_removed':True}
 (P/'intent_router_v11.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
 with open(P/'v11_weights.tsv','w') as f:
  f.write('BIAS\t'+'\t'.join(map(str,bias))+'\n')
  for j,n in enumerate(names):f.write(n+'\t'+'\t'.join(map(str,w[:,j]))+'\n')
 (P/'training_examples_v11.json').write_text(json.dumps({k:[s for s,kk in train if kk==k] for k in L},ensure_ascii=False,separators=(',',':')))
 with open(P/'v11_dev.tsv','w') as f:
  for s,k in valid:f.write(str(L.index(k))+'\t'+s.replace('\t',' ').replace('\n',' ')+'\n')
 print('V11 TRAINED', {k:v for k,v in out.items() if k not in ('weights','intercept')},flush=True)
if __name__=='__main__':main()
