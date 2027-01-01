import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import FancyBboxPatch
r=json.load(open('evaluation_v10.json')); g=r['guarded']; a=r['raw']; p=g['per_category']; labels=list(p)
fig=plt.figure(figsize=(13.5,8.6),dpi=165,facecolor='#f3f6fc')
fig.text(.07,.955,'DECISION TREE 6BR | V10 FINAL',fontsize=26,weight='bold',color='#142d4c')
fig.text(.07,.915,'18 billion synthetic routing tests • Final cloud evaluation',fontsize=16,color='#52667e')
fig.text(.07,.864,f"GUARDED  {g['accuracy']*100:.7f}%",fontsize=18,weight='bold',color='#197c72')
fig.text(.49,.864,f"RAW  {a['accuracy']*100:.7f}%",fontsize=18,weight='bold',color='#436d9c')
fig.text(.07,.831,f"{g['correct']:,} / {g['count']:,} correct",fontsize=12,color='#39516a')
fig.text(.49,.831,f"{a['correct']:,} / {a['count']:,} correct",fontsize=12,color='#39516a')
fig.text(.07,.786,"Target ≥99.9%: NOT MET  |  3,000,000,000 unique strings per category",fontsize=12,weight='bold',color='#ae5637')
ax=fig.add_axes([.17,.37,.57,.37],facecolor='white')
colors=['#549bc5','#dc9354','#7d8abd','#197c72','#8050ac','#68758a']
y=list(range(6)); recall=[100*p[k]['recall'] for k in labels]; raw=[100*a['per_category'][k]['recall'] for k in labels]
ax.barh([i+.16 for i in y],raw,height=.28,color='#b6c4d7',zorder=3,label='Raw recall')
ax.barh([i-.16 for i in y],recall,height=.28,color=colors,zorder=3,label='Guarded recall')
ax.set_yticks(y,labels,fontsize=12,weight='bold');ax.invert_yaxis();ax.set_xlim(0,101);ax.set_xticks([0,20,40,60,80,100]);ax.xaxis.set_major_formatter(PercentFormatter(100));ax.grid(axis='x',alpha=.2,zorder=0);ax.spines[['top','right','left']].set_visible(False);ax.tick_params(length=0)
ax.set_xlabel('Recall (% routed correctly)  |  Colored = guarded, pale = raw',fontsize=10)
fig.text(.75,.735,'GUARDED RECALL',fontsize=10.5,weight='bold',color='#203954');fig.text(.89,.735,'CORRECT',fontsize=10.5,weight='bold',color='#203954')
for i,k in enumerate(labels):
 pos=fig.transFigure.inverted().transform(ax.transData.transform((0,i)))[1]
 fig.text(.752,pos,f"{recall[i]:.6f}%",va='center',fontsize=11,weight='bold',color='#203954')
 fig.text(.89,pos,f"{p[k]['correct']:,}",va='center',fontsize=10.1,color='#203954')

fig.text(.07,.272,f"ACTION  precision {p['ACTION']['precision']*100:.7f}% • {p['ACTION']['false_positives']:,} false ACTION routes",fontsize=13.2,weight='bold',color='#ae5637')
fig.text(.07,.231,f"Training: {r['training_count']:,} examples • {r['weights_count']:,} scalar coefficients • {r['bytes']:,} bytes",fontsize=12,color='#203954')
fig.text(.07,.192,f"English {g['by_language']['EN']['accuracy']*100:.4f}%  |  Hindi {g['by_language']['HI']['accuracy']*100:.4f}%  |  Hinglish {g['by_language']['HINGLISH']['accuracy']*100:.4f}%",fontsize=12,color='#203954')
fig.text(.07,.143,'18,000,000,000 unique normalized strings • 0 exact duplicates (injective construction)',fontsize=11.2,weight='bold',color='#203954')
fig.text(.07,.111,f"{r['grammar']['unique_base_count']:,} base strings with contextual variations; NOT 18 billion independent semantic ideas.",fontsize=10.8,color='#52667e')
fig.text(.07,.079,f"{r['canonical_full_string_checks']:,} full-text inference checks matched. No real phone actions were executed.",fontsize=10.8,color='#52667e')
fig.text(.07,.048,f"Curated challenge: {r['curated_challenge']['guarded_correct']}/{r['curated_challenge']['count']} guarded; real-user/phone accuracy unverified.",fontsize=10.8,color='#52667e')
fig.savefig('Decision_Tree_6BR_V10_Final_Cloud_Benchmark.png',facecolor=fig.get_facecolor())
