import json,subprocess,random,pathlib,hashlib,unicodedata
P=pathlib.Path(__file__).parent;L=['CHAT','ACTION','WEB','MATH','CODING','UNKNOWN'];langs=['EN','HI','HINGLISH'];limits=[1000000000,1000000000,1000000000]
sample=[]
for j,l in enumerate(langs):
 ctx=[(P/f'v10_context_{l}_{z}.txt').read_text().splitlines()for z in range(3)]
 for k in L:
  bases=(P/f'v10_seeds_{k}_{l}.txt').read_text().splitlines();rng=random.Random(101203+j*31+L.index(k))
  for i in rng.sample(range(limits[j]),1000):
   b=i%len(bases);c=i//len(bases);x=c%200;y=c//200%200;z=c//40000%200
   sample.append((k,l,i,bases[b]+' ⟬'+ctx[0][x]+' | '+ctx[1][y]+' | '+ctx[2][z]+'⟭'))
norm=lambda x:unicodedata.normalize('NFKC',x).casefold().strip()
assert len(sample)==18000 and len({norm(x[3])for x in sample})==18000
txt='\n'.join(x[3]for x in sample)+'\n'
a=subprocess.check_output(['./v9_canonical_cli'],input=txt,text=True).splitlines();b=subprocess.check_output(['./v10_canonical_cli'],input=txt,text=True).splitlines();assert len(a)==len(b)==len(sample)
names=['v9_raw','v9_guarded','v10_raw','v10_guarded'];mat={s:[[0]*6 for _ in L]for s in names};rows=[]
for (k,l,i,text),x,y in zip(sample,a,b):
 pred=[L[int(v)]for v in (x+' '+y).split()];rows.append(dict(expected=k,language=l,index=i,text=text,**dict(zip(names,pred))))
 for f,p in zip(names,pred):mat[f][L.index(k)][L.index(p)]+=1
def summarize(m):
 n=sum(map(sum,m));correct=sum(m[i][i]for i in range(6));per={}
 for i,k in enumerate(L):
  tp=m[i][i];actual=sum(m[i]);pred=sum(row[i]for row in m);per[k]={'correct':tp,'count':actual,'recall':tp/actual,'precision':tp/pred if pred else 0,'false_positives':pred-tp}
 return {'count':n,'correct':correct,'accuracy':correct/n,'per_category':per,'confusion_matrix':m}
out={f:summarize(mat[f]) for f in names};out['sample']={'count':18000,'strata':'1000 per category/language','source':'frozen V10 holdout sampled full text; identical canonical inputs for V9/V10; not extra 18B cases','sha256':hashlib.sha256(txt.encode()).hexdigest()}
(P/'comparison_v9_v10_same_holdout.json').write_text(json.dumps(out,indent=2))
for f in names:print(f,out[f]['correct'],out[f]['accuracy'],out[f]['per_category']['ACTION'])
