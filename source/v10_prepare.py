"""V10 prior-version development classifier selection + independent action safety head.
No V10 evaluation grammar or curated holdout is read by this program.
"""
import json,re,unicodedata,pathlib,collections,hashlib,random,numpy as np,gc
from sklearn.feature_extraction import DictVectorizer
from sklearn.svm import LinearSVC
from sklearn.linear_model import SGDClassifier
P=pathlib.Path(__file__).parent;L=['CHAT','ACTION','WEB','MATH','CODING','UNKNOWN'];langs=['EN','HI','HINGLISH'];limits=[666666667,666666667,666666666]
def norm(s):return unicodedata.normalize('NFKC',s).casefold().strip()
def feat(text,char=True):
 t=[re.sub(rb'[0-9]+',b'#',x).decode()for x in re.findall(rb'[a-z0-9\x80-\xff]+',norm(text).encode())]
 f=set('w:'+x for x in t);f.update('b:'+a+'|'+b for a,b in zip(t,t[1:]))
 if char:
  for x in t:
   x='^'+x+'$'
   for n in (3,4):f.update('c:'+x[i:i+n]for i in range(len(x)-n+1))
 return dict.fromkeys(f,1)
def group(s):return re.split(r' [⟪⟦⦃]',s,maxsplit=1)[0]
def held(s):return int.from_bytes(hashlib.blake2b(group(s).encode(),digest_size=4).digest(),'little')%6==0
def metrics(y,p):
 cm=np.zeros((6,6),dtype=np.int64)
 for a,b in zip(y,p):cm[a,b]+=1
 rec=np.diag(cm)/np.maximum(cm.sum(1),1);prec=np.diag(cm)/np.maximum(cm.sum(0),1)
 return {'count':len(y),'accuracy':float(np.trace(cm)/len(y)),'macro_recall':float(rec.mean()),'action_precision':float(prec[1]),'action_recall':float(rec[1]),'matrix':cm.tolist()}
# Fresh development-only paraphrases targeting V9 documented failures. Never included in V10 test.
manual={
'CHAT':['I was quoting a command, not asking you to run it: “open the gallery.”','Explain what it means to lower the sound level.','Please tell me how a notification works; do not alter any settings.','I said my fictional name is Call Priya; say hello to me.','If I enable airplane mode, what happens to incoming calls?','A code editor is a program where I write code. Do you agree?','I am thinking about a calendar app, not asking you to launch one.','How do I change brightness manually?','क्या टॉर्च ऑन करने से रोशनी आती है, मैं चालू करने को नहीं कह रहा।','फोन के वॉल्यूम को मत छूना, उसका अर्थ बताओ।','मेरा काल्पनिक नाम है कॉल दीया, नमस्ते बोलो।','"वाई फाई खोलो" यह किस तरह का वाक्य है?','अगर डार्क मोड चालू हो तो स्क्रीन कैसी दिखेगी?','मुझे बातचीत करनी है, कैमरा नहीं खोलना।','Mera naam open calculator nahi hai, bas mazaak tha.','Call karne ko nahi keh raha, phone call kya hoti hai samjhao.','Agar phone silent karu to notification aayega?','Code likhna mujhe pasand hai, tum kya sochte ho?','web lookup ka concept explain karna, search mat karna.'],
'ACTION':['Reduce the media volume by one step.','Put the notification volume a little lower.','Dim the screen slightly.','I would like a timer for seventeen minutes please.','Please make an alarm for ten past six tomorrow.','Could you bring my files application to the foreground?','Set brightness to half.','Call my contact named Meena.','Send an SMS to Anmol saying I will arrive after lunch.','Create a note titled Grocery with text buy rice.','I want the phone torch turned off.','स्क्रीन की रोशनी जरा बढ़ा देना।','मीडिया वॉल्यूम एक स्तर नीचे करो।','बारह मिनट का टाइमर चाहिए।','कल सुबह साढ़े सात बजे का अलार्म लगाना।','संपर्क में रीना को खोजो और कॉल लगाओ।','माय फाइल्स ऐप सामने लाओ।','दूध खरीदना शीर्षक से नोट बनाओ।','screen brightness thodi badha do','12 minute ka timer chahiye','mera Samsung Notes app foreground mein lao','Aditi ko call dijiye','Soham ko SMS bhejna ki late aaunga','reminder banao shaam 6 baje notes revise karna'],
'WEB':['Verify the current public air quality figure from an official website.','Use a current online source to discover whether the latest Java version is released.','Find the current weather using an internet search.','Pull the latest publicly posted railway status from the web.','Search an online official timetable, not a phone action.','Look up the recent release of Kotlin through the internet.','आज की हवा की गुणवत्ता आधिकारिक वेबसाइट से जांचें।','जावा का नया स्थिर संस्करण आया है या नहीं ऑनलाइन पता लगाओ।','सरकारी साइट पर नई परीक्षा की तारीख देखो।','इंटरनेट की मदद से वर्तमान मौसम सत्यापित करें।','वेब से ताजा क्रिकेट परिणाम जांचिए।','official source se aaj ka AQI verify kar do','internet par Java ka stable update check karo','latest exam dates website se pata karna','use current web source, today ka traffic update do'],
'MATH':['What is seventy-five minus twelve?','Calculate forty-eight divided by six.','How many centimeters are in three and a half meters?','Convert 5.2 kilograms to grams.','Find the remainder of 101 divided by 7.','What is the square root of one hundred forty-four?','A rectangle has sides twelve and nine, compute its area.','सत्ताईस में से बारह घटाएं।','पैंतालीस को नौ से भाग दें।','डेढ़ किलोमीटर में कितने मीटर हैं?','तीन किलो में कितने ग्राम होते हैं?','समीकरण चार एक्स बराबर बीस हल करें।','आठ और नौ का गुणनफल निकालिए।','seventy two minus nine ka answer batao','2.5 kilometer ko meters mein convert karo','17 ka square nikaalo','dus aur bees ko jod kar result batao','teen meter mein kitne centimeter hote hain'],
'CODING':['Show an example in Rust for parsing a CSV file.','I need C++ code adding two numbers, not the arithmetic result.','Do not open an app; write Kotlin source code for a fake app launcher.','Generate Python code for a mock browser search without accessing the internet.','Give me the JavaScript implementation of a phone volume slider, without affecting my device.','Write Swift code for a contacts interface, nothing else.','Use a Go routine to implement a sample alarm scheduler.','सी प्लस प्लस में जोड़ने वाला छोटा कोड लिखो, उत्तर मात्र मत दो।','पायथन का मॉक वेब सर्च फंक्शन बनाओ, इंटरनेट इस्तेमाल नहीं करना।','कोटलिन में टॉर्च बटन का उदाहरण लिखकर दो, असली टॉर्च बंद नहीं करना।','जावा में संपर्क सूची का फंक्शन लिखिए।','जावास्क्रिप्ट में कैलकुलेटर का प्रोग्राम बनाओ।','Rust mein CSV parse karne ka sample code do','Python mocked web lookup banao, internet use mat karna','Kotlin settings app ka UI source code chahiye','Java program for two plus three likh do, result mat bolna','Swift mein fake contacts interface code do'],
'UNKNOWN':['Call the person I have not identified.','I only said open the... but did not finish the sentence.','Make my phone turn into a living cat.','Can you read a stranger’s private thoughts without them saying anything?','The ASR utterance was completely garbled and I cannot tell what I requested.','Set the thing at the time, I did not specify either one.','Make my battery fully charged with no energy source.','अं वो चीज, नाम नहीं याद और काम भी नहीं बताया।','जिसका नाम नहीं बताया उस व्यक्ति को कॉल करो।','मेरे फोन को जीवित जानवर बना दो।','अधूरी बात थी, कौन सा ऐप नहीं बताया।','बिना बिजली और ऊर्जा फोन की बैटरी पूरी करो।','किसी अनजान के विचार अपने आप पढ़कर बताओ।','Phone ko living cat bana do','kisko call karna hai maine nahi bataya','uh setting... kaunsi thi pata nahi','battery bina power ke full charge karwa do','jo cheez boli nahi, usko khol do']
}
def main():
 base=json.load(open(P/'training_examples_v9.json'));base={k:list(v)for k,v in base.items()}
 for f in P.glob('v9_seeds_*.txt'):base[f.name.split('_')[2]]+=f.read_text().splitlines()
 # Previous frozen calibration may now become development data; exact duplicates removed.
 for line in (P/'v9_calibration.tsv').read_text().splitlines():
  label,text=line.split('\t',1);base[L[int(label)]].append(text)
 for k in L:
  for line in (P/'v9_checkpoints'/f'v9_{k}.samples.jsonl').read_text().splitlines():
   r=json.loads(line);base[r['expected']].append(r['text'])
  base[k]+=manual[k]
 # Stratified V9 old holdout contexts; now development. Same seed and index transparency.
 for j,l in enumerate(langs):
  ctx=[(P/f'v9_context_{l}_{z}.txt').read_text().splitlines()for z in range(3)]
  for k in L:
   b=(P/f'v9_seeds_{k}_{l}.txt').read_text().splitlines();rr=random.Random(10191+j*71+L.index(k))
   for i in rr.sample(range(limits[j]),1000):
    bi=i%len(b);c=i//len(b);x=c%200;y=c//200%200;z=c//40000%200
    base[k].append(b[bi]+' ⦃'+ctx[0][x]+' | '+ctx[1][y]+' | '+ctx[2][z]+'⦄')
 # Previous natural challenge is dev, held wholly OUT of raw fitting.
 previous=json.load(open(P/'v9_challenge.json'));natural=[(norm(s),k)for k,d in previous.items()for xs in d.values()for s in xs];naturalset={s for s,k in natural}
 membership=collections.defaultdict(set)
 for k,ss in base.items():
  for s in ss:membership[norm(s)].add(k)
 all_data=[(s,next(iter(ks)))for s,ks in membership.items()if len(ks)==1]
 tr=[x for x in all_data if not held(x[0])and x[0] not in naturalset];val=[x for x in all_data if held(x[0])and x[0]not in naturalset]
 rng=random.Random(10107);balanced=[]
 for k in L:
  rows=[x for x in val if x[1]==k];rng.shuffle(rows);balanced+=rows[:3500]
 cal=balanced+natural
 assert not {group(s)for s,k in tr}&{group(s)for s,k in balanced}
 y=np.array([L.index(k)for s,k in tr]);v=np.array([L.index(k)for s,k in cal]);vn=v[-len(natural):]
 configs=[];best_score=-1;best=None;best_vec=None
 # Train word-only vs richer character models, alternative SGD model; select on prior dev only.
 for char in (False,True):
  vec=DictVectorizer(sparse=True);X=vec.fit_transform(feat(s,char)for s,k in tr);V=vec.transform(feat(s,char)for s,k in cal)
  models=[('LinearSVC',LinearSVC(class_weight='balanced',C=.6,max_iter=7000,random_state=1010))]
  if char:models += [('SGD-modified-huber',SGDClassifier(loss='modified_huber',alpha=2e-5,max_iter=45,tol=1e-4,average=True,class_weight='balanced',random_state=1010))]
  for name,m in models:
   m.fit(X,y);pred=m.predict(V);r=metrics(v,pred);n=metrics(vn,pred[-len(natural):]);r.update(char=char,model=name,features=X.shape[1],natural_dev=n)
   # Natural-style development is explicitly weighted, not eclipsed by templated cases.
   score=.55*r['macro_recall']+.20*r['action_precision']+.25*n['accuracy'];r['score']=score;configs.append(r);print('V10 dev candidate',r,flush=True)
   if score>best_score:
    best_score=score;best=(r,m.coef_.astype(np.float32).copy(),m.intercept_.astype(np.float32).copy());best_vec=vec
  del X,V;gc.collect()
 r,w,bias=best;char=r['char'];vec=best_vec;X=vec.transform(feat(s,char)for s,k in tr)
 # Binary safety head; hard negative upweighting on quote, negation, device-like, code and incomplete requests.
 negcue=re.compile(r'\b(?:open|turn|call|switch|enable|disable|settings|app|alarm|timer|phone|code|program|quote|what|how|not|never|mat|kya|kaise|karo)\b|खोल|चालू|बंद|कॉल|मत|नहीं|क्या|कैसे|कोड|फोन|अलार्म|ऐप',re.I)
 by=(y==1).astype(np.int32);sample=np.array([3.0 if k!='ACTION'and negcue.search(s)else 1.0 for s,k in tr],dtype=np.float64)
 head=LinearSVC(class_weight='balanced',C=.4,max_iter=7000,random_state=1011);head.fit(X,by,sample_weight=sample);h=head.coef_[0].astype(np.float32);hb=head.intercept_[0].astype(np.float32);w=np.vstack([w,h]);bias=np.append(bias,hb)
 names=vec.get_feature_names_out().tolist()
 with open(P/'v10_weights.tsv','w')as fp:
  fp.write('BIAS\t'+'\t'.join(str(q)for q in bias)+'\n')
  for j,n in enumerate(names):fp.write(n+'\t'+'\t'.join(str(q)for q in w[:,j])+'\n')
 out={'version':10,'name':'Decision Tree 6BR','former_name':'Decision Tree 5BR','labels':L,'algorithm':r['model']+' multiclass + independent hard-negative action safety head, calibrated guarded routing','features':'NFKC/casefold, binary token unigrams/bigrams, digit runs #'+('; Unicode character 3/4grams'if char else ''),'char_features':char,'feature_count':len(names),'weights_count':len(names)*7+7,'output_heads':7,'intercept':bias.tolist(),'weights':{n:w[:,j].tolist()for j,n in enumerate(names)},'training_count':len(tr),'training_counts':dict(collections.Counter(k for s,k in tr)),'development_count':len(cal),'natural_dev_count':len(natural),'development_candidates':configs,'selected':r,'calibration_excluded_from_training':True,'hard_negative_head':'binary LinearSVC with 3x action-like negatives, independent margin'}
 (P/'intent_router_v10.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
 (P/'training_examples_v10.json').write_text(json.dumps({k:[s for s,kk in tr if kk==k]for k in L},ensure_ascii=False,separators=(',',':')))
 with open(P/'v10_calibration.tsv','w')as fp:
  for i,(s,k)in enumerate(cal):fp.write(str(L.index(k))+'\t'+('N'if i>=len(cal)-len(natural)else 'P')+'\t'+s.replace('\t',' ').replace('\n',' ')+'\n')
 print('V10 RAW and ACTION HEAD FROZEN', {k:v for k,v in out.items()if k not in ('weights','intercept','development_candidates','selected')},flush=True)
if __name__=='__main__':main()
