"""Frozen fresh five-category synthetic grammar. Each distinct base/context tuple evaluated."""
from pathlib import Path
import itertools as it,json,random,hashlib,unicodedata
import v10_grammar as old
P=Path(__file__).parent
L=['CHAT','ACTION','WEB','MATH','CODING']; LANG=['EN','HI','HINGLISH']
OPEN='⦗'; CLOSE='⦘'
def norm(s):return unicodedata.normalize('NFKC',s).casefold().strip()
def fmt(patterns,values):return [p.format(x=x) for p,x in it.product(patterns,values)]
def bases(k,l):
 j=LANG.index(l)
 if k=='CHAT':
  p=[['Could we have a conversation about {x}?','Give a plain-language introduction to {x}.','What makes {x} interesting to study?','I want to understand {x}, not change anything.','Share three background facts about {x}.'],
  ['{x} पर सामान्य बातचीत करें?','{x} का सरल परिचय दीजिए।','{x} का अध्ययन दिलचस्प क्यों है?','{x} समझना है, कुछ बदलना नहीं।','{x} की तीन मूल बातें बताइए।'],
  ['{x} par natural conversation karte hain?','{x} ka seedha introduction batao.','{x} padhna interesting kyun hai?','{x} samajhna hai, kuch change nahi karna.','{x} ki teen background baatein batao.']][j]
  return fmt(p,old.topics_hi if j==1 else old.topics)
 if k=='ACTION':
  a=[['Take me straight to the {x} app now.','Bring the installed {x} app forward please.','Open {x} on my handset, please.','I want the {x} application opened.','Launch {x} for me on this device.'],
  ['मुझे अभी सीधे {x} ऐप पर ले जाइए।','कृपया इंस्टॉल किया हुआ {x} ऐप सामने लाएं।','मेरे हैंडसेट में {x} खोल दीजिए।','{x} एप्लीकेशन खोलना चाहता हूं।','इस डिवाइस पर {x} लॉन्च करें।'],
  ['mujhe abhi seedhe {x} app mein le chalo.','installed {x} app ko samne lao please.','mere handset mein {x} kholo please.','{x} application open kar do.','is device par {x} launch karo.']][j]
  b=[['Switch {x} on for me now.','Please switch off {x} on the phone.','Enable the {x} setting on my device.','Turn {x} off, please.'],
  ['मेरे लिए अभी {x} चालू कीजिए।','फोन पर {x} बंद कर दीजिए।','डिवाइस में {x} सेटिंग सक्रिय करें।','{x} को ऑफ कर दें।'],
  ['abhi {x} on kar do mere liye.','phone par {x} band kar dijiye.','device mein {x} setting enable kar do.','{x} ko off kar do please.']][j]
  c=[['Start a countdown timer of {x} minutes, please.','Set a reminder in {x} minutes to stretch.'],['{x} मिनट का काउंटडाउन टाइमर शुरू करें।','स्ट्रेच करने का रिमाइंडर {x} मिनट बाद लगाएं।'],['{x} minute ka countdown timer start karo.','{x} minute baad stretch karne ka reminder set karo.']][j]
  return fmt(a,old.apps_hi if j==1 else old.apps)+fmt(b,old.settings_hi if j==1 else old.settings)+fmt(c,range(3,48))
 if k=='WEB':
  p=[['Check the currently published online {x} for {y}, please.','Find a credible live website reporting {x} around {y}.','Search the internet for updated public details on {x} in {y}.','Can you verify the newest public information about {x} in {y} from the web?'],
  ['{y} के लिए अभी प्रकाशित ऑनलाइन {x} जांचें।','{y} में {x} बताने वाली विश्वसनीय लाइव वेबसाइट ढूंढिए।','{y} में {x} के नए सार्वजनिक विवरण इंटरनेट पर खोजें।','वेब से {y} की {x} की नवीनतम सार्वजनिक जानकारी सत्यापित करें।'],
  ['{y} ke liye currently published online {x} check karo.','{y} mein {x} report karne wali credible live website dhoondho.','{y} mein {x} ki updated public details internet par search karo.','web se {y} ke {x} ki newest public information verify karo.']][j]
  return [s.format(x=x,y=y) for s,x,y in it.product(p,old.news_hi if j==1 else old.news,old.places)]
 if k=='MATH':
  p=[['Determine the sum of {a} and {b}, showing arithmetic.','Calculate the quotient when {b} is divided by {a}.','Find the area of a rectangle of length {b} and breadth {a}.','Work out {a} percent of {b}.','Solve for x in {a}x + {b} = 98765.'],
  ['{a} और {b} का योग गणना सहित ज्ञात करें।','{b} को {a} से भाग देने पर भागफल निकालें।','लंबाई {b} और चौड़ाई {a} के आयत का क्षेत्रफल ज्ञात करें।','{b} का {a} प्रतिशत गणना करें।','{a}x + {b} = 98765 समीकरण में x ज्ञात करें।'],
  ['{a} aur {b} ka sum arithmetic ke saath nikaalo.','{b} ko {a} se divide karne ka quotient calculate karo.','length {b} breadth {a} wale rectangle ka area find karo.','{b} ka {a} percent work out karo.','{a}x + {b} = 98765 mein x solve karo.']][j]
  return [s.format(a=a,b=b) for s,a,b in it.product(p,range(17,39),range(4101,4134))]
 p=[['Provide a complete {x} code example implementing {y}, no actual device changes.','Write only a runnable {x} sample for {y}.','Generate a commented implementation of {y} using {x}.','Show sample {x} source code to test {y}.'],
 ['{y} लागू करने वाला पूरा {x} कोड उदाहरण दें, असली डिवाइस न बदलें।','{y} के लिए केवल चलने योग्य {x} नमूना लिखें।','{x} में {y} का टिप्पणी सहित इम्प्लीमेंटेशन बनाएं।','{y} टेस्ट करने वाला {x} स्रोत कोड दिखाइए।'],
 ['{y} implement karne wala complete {x} code example do, actual device change mat karo.','{y} ke liye sirf runnable {x} sample likho.','{x} use karke {y} ka commented implementation generate karo.','{y} test karne ka sample {x} source code dikhao.']][j]
 return [s.format(x=x,y=y) for s,x,y in it.product(p,old.plangs,old.tasks)]
def main():
 prior=set()
 for f in P.glob('training_examples_v*.json'):
  for rows in json.load(open(f)).values():prior.update(map(norm,rows))
 for v in (7,8,9,10):
  for f in P.glob(f'v{v}_seeds_*.txt'):prior.update(map(norm,f.read_text().splitlines()))
 for f in P.glob('v*_calibration.tsv'):
  prior.update(norm(x.split('\t')[-1]) for x in f.read_text().splitlines())
 assert all(unicodedata.normalize('NFKC',c)==c for c in [OPEN,CLOSE])
 assert not any(OPEN in s or CLOSE in s for s in prior)
 seen=set();meta={}
 for l in LANG:
  # V10's neutral language pools are kept for comparability; new marker and new base families.
  for z in range(3):
   pool=(P/f'v10_context_{l}_{z}.txt').read_text().splitlines()
   assert len(set(map(norm,pool)))==200 and all(OPEN not in s and CLOSE not in s and '|' not in s for s in pool)
   (P/f'v11_context_{l}_{z}.txt').write_text('\n'.join(pool)+'\n')
  for k in L:
   rows=sorted(set(map(norm,bases(k,l)))-prior)
   assert len(rows)*200**3>=1_000_000_000,(k,l,len(rows))
   assert not seen.intersection(rows),(k,l)
   assert all(OPEN not in s and CLOSE not in s and '|' not in s and '\n' not in s for s in rows)
   seen.update(rows);random.Random(1111+LANG.index(l)*31+L.index(k)).shuffle(rows)
   f=P/f'v11_seeds_{k}_{l}.txt';f.write_text('\n'.join(rows)+'\n')
   meta[f'{k}/{l}']={'unique_base_count':len(rows),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'target':1000000000,'context_counts':[200]*3}
 out={'version':11,'labels':L,'unique_base_count':len(seen),'target':15000000000,'format':'normalized base + ⦗context1 | context2 | context3⦘','proof':'globally distinct normalized bases; shared unique neutral context pools; reserved new marker; injective mixed-radix enumeration; exact exclusion of previous base and training strings','limitations':'15B distinct normalized strings, not 15B independent semantic ideas; correlated neutral contexts, no real actions or real-world accuracy claim','groups':meta}
 (P/'v11_grammar_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 print('V11 unique test bases:',len(seen),meta)
if __name__=='__main__':main()
