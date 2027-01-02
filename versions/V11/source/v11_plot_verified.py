import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
p=Path(__file__).parent;m=json.loads((p/'evaluation_v11.json').read_text());L=m['labels']
fig,ax=plt.subplots(figsize=(12,6.6));fig.patch.set_facecolor('#f7f9fb');ax.set_facecolor('#ffffff')
x=np.arange(5);w=.33
a=ax.bar(x-w/2,[m['raw']['per_category'][k]['recall']*100 for k in L],w,label='Raw five-class',color='#4178A4')
b=ax.bar(x+w/2,[m['guarded']['per_category'][k]['recall']*100 for k in L],w,label='Guarded routing',color='#14A38B')
ax.bar_label(a,fmt='%.3f%%',padding=3,fontsize=9);ax.bar_label(b,fmt='%.3f%%',padding=3,fontsize=9)
ax.set_xticks(x,L);ax.set_ylabel('Category recall (%)');ax.set_ylim(0,112);ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
fig.suptitle('Decision Tree 5BR V11 | Frozen cloud benchmark',x=.07,y=.965,ha='left',fontweight='bold',fontsize=18)
fig.text(.07,.912,'15,000,000,000 individually evaluated unique synthetic strings • 0 duplicates • 5 categories',fontsize=10,color='#405365')
fig.legend(loc='upper left',bbox_to_anchor=(.07,.875),ncol=2,frameon=False,fontsize=10)
fig.text(.07,.105,f"RAW ACCURACY  {m['raw']['accuracy']:.4%}       GUARDED ACCURACY  {m['guarded']['accuracy']:.4%}       ACTION PRECISION  {m['guarded']['per_category']['ACTION']['precision']:.4%}",fontsize=10,fontweight='bold',color='#203344')
fig.text(.07,.065,f"Safety: {m['guarded']['per_category']['ACTION']['false_positive']:,} false ACTION classifications; no phone actions executed. 40,926 base forms; not independent semantic ideas or real-world accuracy.",fontsize=9,color='#9d3b22')
fig.subplots_adjust(left=.075,right=.97,top=.80,bottom=.18)
fig.savefig(p/'Decision_Tree_5BR_V11_Cloud_Benchmark.png',dpi=180,bbox_inches='tight');plt.close(fig)
