import json,subprocess,unicodedata,glob,pathlib
L=['CHAT','ACTION','WEB','MATH','CODING','UNKNOWN'];norm=lambda x:unicodedata.normalize('NFKC',x).casefold().strip()
c=json.load(open('v10_challenge.json'));rows=[(k,l,norm(s))for k,d in c.items()for l,xs in d.items()for s in xs]
assert len(rows)==180 and len({x[2]for x in rows})==180
train={norm(s)for v in json.load(open('training_examples_v10.json')).values()for s in v};cal={x.split('\t',2)[2]for x in pathlib.Path('v10_calibration.tsv').read_text().splitlines()};base={s for f in glob.glob('v10_seeds_*.txt')for s in open(f).read().splitlines()}
assert not {x[2]for x in rows}&(train|cal|base)
p=subprocess.check_output(['./v10_canonical_cli'],input='\n'.join(x[2]for x in rows)+'\n',text=True).splitlines();assert len(p)==180
out=[];a=b=fp=tp=0
for (k,l,s),z in zip(rows,p):
 x,y=map(int,z.split());x,y=L[x],L[y];a+=x==k;b+=y==k;fp+=y=='ACTION'and k!='ACTION';tp+=y=='ACTION'and k=='ACTION'
 out.append(dict(expected=k,language=l,text=s,raw=x,route=y))
r=dict(count=180,raw_correct=a,raw_accuracy=a/180,guarded_correct=b,guarded_accuracy=b/180,false_action_count=fp,action_precision=tp/(tp+fp)if tp+fp else 0,action_recall=tp/30,results=out,note='Separate manually authored natural-style challenge (not human recordings), exact-disjoint from V10 training/calibration/main bases; excluded from 18B count; no tuning.')
pathlib.Path('evaluation_v10_challenge.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
print({k:v for k,v in r.items()if k!='results'})
print('Guarded challenge failures',[(x['expected'],x['route'],x['text'])for x in out if x['route']!=x['expected']])
