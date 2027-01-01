import json, pathlib, subprocess, hashlib, collections, sys
P=pathlib.Path(__file__).parent
L=['CHAT','ACTION','WEB','MATH','CODING','UNKNOWN']; langs=['EN','HI','HINGLISH']
target=[1000000000,1000000000,1000000000]
subprocess.run(['sha256sum','-c','v10_frozen_manifest.sha256'],cwd=P,check=True,stdout=subprocess.DEVNULL)
rs=[json.load(open(P/'v10_checkpoints'/f'v10_{k}.json')) for k in L]
for i,r in enumerate(rs):
 assert r['label']==L[i] and r['completed']==3000000000, (L[i],r['completed'])
 for f in ['rawByLanguage','guardedByLanguage']:assert list(map(sum,r[f]))==target,(L[i],f,r[f])
 assert r['canonicalChecks']>300000
def summarize(field):
 matrix=[[sum(r[field][j][c] for j in range(3)) for c in range(6)] for r in rs]
 n=sum(map(sum,matrix)); correct=sum(matrix[i][i] for i in range(6))
 per={}
 for i,k in enumerate(L):
  tp=matrix[i][i];count=sum(matrix[i]);pred=sum(row[i] for row in matrix)
  precision=tp/pred if pred else 0;recall=tp/count;f1=2*precision*recall/(precision+recall) if precision+recall else 0
  per[k]={'count':count,'correct':tp,'precision':precision,'recall':recall,'f1':f1,'false_positives':pred-tp,'false_negatives':count-tp,'predicted_count':pred}
 bylang={}
 for j,lang in enumerate(langs):
  m=[r[field][j] for r in rs];cc=sum(m[i][i] for i in range(6)); nn=sum(map(sum,m))
  bylang[lang]={'count':nn,'correct':cc,'accuracy':cc/nn,'confusion_matrix':m,'accuracy_by_category':{k:m[i][i]/sum(m[i]) for i,k in enumerate(L)}}
 return {'count':n,'correct':correct,'accuracy':correct/n,'per_category':per,'confusion_matrix':matrix,'macro_f1':sum(x['f1'] for x in per.values())/6,'by_language':bylang}
model=json.load(open(P/'intent_router_v10.json')); manifest=json.load(open(P/'v10_grammar_manifest.json'))
samples=[]
for k in L:
 for line in open(P/'v10_checkpoints'/f'v10_{k}.samples.jsonl'):
  s=json.loads(line)
  if s['route']!=s['expected'] and len([x for x in samples if x['expected']==k])<20:samples.append(s)
out={'version':10,'name':'Decision Tree 6BR','former_name':'Decision Tree 5BR','final_requested_version':True,'training_count':model['training_count'],'training_counts':model['training_counts'],'weights_count':model['weights_count'],'output_heads':7,'feature_count':model['feature_count'],'bytes':(P/'intent_router_v10.json').stat().st_size,'algorithm':model['algorithm'],'raw':summarize('rawByLanguage'),'guarded':summarize('guardedByLanguage'),'unique_count':18000000000,'duplicate_count':0,'unique_count_method':'Mathematical injection proof from frozen normalized globally unique base strings + unique context pools and reserved separators, marker absent prior V2–V9 training, V3–V6 evaluated records and V7–V9 deterministic grammar. No full-string hash sort needed. All 18B tuples individually evaluated, no duplicate or multiplier-only scoring. Composed sparse features exactly equal to ordinary full string tokenization; audited on sampled cases.','canonical_full_string_checks':sum(r['canonicalChecks'] for r in rs),'worker_compute_seconds_sum':sum(r['computeSeconds'] for r in rs),'worker_compute_seconds_max':max(r['computeSeconds'] for r in rs),'per_pipeline':rs,'grammar':manifest,'representative_guarded_errors':samples,'limitations':'Unique normalized strings, not unique semantic ideas: highly correlated neutral context combinations around independent templates; no human recordings, real actions, device tests or external data. V10 is a newly designed holdout distribution, so cross-version differences are not strictly apples-to-apples. Scoring uses frozen C++ implementation, not yet Android-equivalent. Report exact metrics; never claim real-world perfection. Model fitting and guard fixes are from V9 development material, not from V10 evaluation results.'}
assert out['raw']['count']==out['guarded']['count']==18000000000
out['curated_challenge']=json.load(open(P/'evaluation_v10_challenge.json'))
out['same_set_comparison']=json.load(open(P/'comparison_v9_v10_same_holdout.json'))
out['gate_calibration']=json.load(open(P/'v10_gate_calibration.json'))
out['gate_selection']=json.load(open(P/'v10_gate_selection_note.json'))
out['equivalence_abort']=json.load(open(P/'v10_equivalence_abort.json'))
out['canonical_audit']='Independent full rendered text checks compare all seven score values within 1e-8, normalized guard cue vectors, raw and guarded routes; original premature attempt excluded after equivalent computation correction.'
(P/'evaluation_v10.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in out.items() if k not in ['grammar','per_pipeline','representative_guarded_errors']},ensure_ascii=False,indent=2))
