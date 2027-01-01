// V10 streaming full-model evaluation. Token feature extraction is factored by neutral context segments;
// every case independently sums unique features and computes raw + guarded outputs, not multiplied counts.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <regex>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
namespace fs=std::filesystem;
using I=uint64_t;
const vector<string> labels={"CHAT","ACTION","WEB","MATH","CODING","UNKNOWN"};
const vector<string> langs={"EN","HI","HINGLISH"};
enum : unsigned { IMPOSSIBLE=1, NEG=2, META=4, TOGGLE=8, SETTING=16, LAUNCH=32, APP=64, SCHEDULE=128, TIME=256, ADJUST=512, LEVEL=1024, CONTACT=2048, RECIPIENT=4096, DOCUMENT=8192, CONTENT=16384, INCOMPLETE=32768, PHONE=65536, SCHEDVERB=131072, CODETERM=262144, CODEREQ=524288, WEBTERM=1048576, WEBREQ=2097152, MATHREQ=4194304, NUMBER=8388608, QUERY=16777216, CODESTRONG=33554432, WEBSTRONG=67108864, DIRECT_RECIPIENT=134217728 };
bool any(const string&s,initializer_list<const char*> xs){for(auto x:xs)if(s.find(x)!=string::npos)return true;return false;}
struct GateConfig{double accept=0,head=0,recover=999,repair=0;bool metaChat=true,blockImpossible=true;};
GateConfig gate;
bool positive(unsigned f){
  return ((f&TOGGLE)&&(f&(SETTING|APP))) || ((f&LAUNCH)&&(f&APP)) ||
    ((f&SCHEDULE)&&(f&(TIME|CONTENT))&&(f&SCHEDVERB)) || ((f&ADJUST)&&(f&LEVEL)) ||
    ((f&CONTACT)&&(f&RECIPIENT)) || ((f&DOCUMENT)&&(f&CONTENT));
}
unsigned flags(string s){
 // Preserve DND setting, then normalize punctuation/spacing for lexical cues.
 for(string p:{"do not disturb","डू नॉट डिस्टर्ब"}){size_t i;while((i=s.find(p))!=string::npos)s.replace(i,p.size(),"dnd");}
 string plain=s;
 for(char&c:plain)if((unsigned char)c<128&&!isalnum((unsigned char)c)&&c!='\''&&c!='|')c=' ';
 for(string p:{"।","॥","“","”","’","‘","…"}){size_t i;while((i=plain.find(p))!=string::npos)plain.replace(i,p.size(),p=="’"?"'":" ");}
 // Collapse repeated blanks but preserve markers at field boundaries, ensuring composed flag
 // inference has same match semantics as full text for all neutral context construction.
 string z=" ";for(char c:plain){if(c==' '&&z.back()==' ')continue;z+=c;}if(z.back()!=' ')z+=' ';
 unsigned f=0;
 if(any(z,{"teleport","time travel","time machine","without energy","without electricity","living bird","flying dragon","read a mind","read someone","mind read","before today","make tomorrow","turn into a","into a living","magic object","impossible magic","invisible by magic","जादू","टेलीपोर्ट","जीवित पक्षी","पक्षी बना","मन पढ़","बिना ऊर्जा","बिना बिजली","टाइम मशीन","समय यात्रा","असंभव","time travel","bina electricity","bina energy","living bird","magic object"}))f|=IMPOSSIBLE;
 if(any(z,{"unintelligible","inaudible","no identifiable target","without a target","no target","no name","unnamed thing","unspecified","cannot remember what","cannot identify","not intelligible","not specify","not said","undefined reference","incomplete command","incomplete sounds","request is incomplete","garbled","mumbling","whatever that was","whatever that one","कौन सी चीज","बिना लक्ष्य","लक्ष्य नहीं","नाम नहीं बताया","अस्पष्ट","अधूरा","पहचान नहीं","पूरा नहीं बोला","क्या खोलना है मैंने नहीं","बिना बताए","किसे कॉल","किसे संदेश","बताऊंगा नहीं","pata nahi","bataya hi nahi","target nahi","target kho gaya","bina target","unnamed cheez","identify nahi","unintelligible","wo wala but","yaad nahi","adhura","half command","half sentence","specify nahi"}))f|=INCOMPLETE;
 if(any(z,{" don't "," do not "," won't "," never "," not asking"," no action"," leave it alone"," leave unchanged","without changing"," not to ","must not"," turn nothing"," मत "," नहीं बदल","नहीं करना","नहीं कह रहा"," नही ","नहीं खोल","बदलना नहीं"," nahi kar"," nahi keh"," mat ","nahin kar","bina changes"," action nahi","actual app mat","phone action mat"}))f|=NEG;
 if(any(z,{" what does "," what do they mean"," what is "," what are "," what might "," how does "," how do i "," how can i "," how to "," why "," explain "," describe "," help me understand"," definition "," meaning "," concept "," purpose "," in an example "," hypothetical"," when people say"," if someone "," if i say"," if you say"," if someone says"," the phrase "," the words "," quotes "," quote "," just talk"," talking about"," discuss "," discussing "," say hello"," greeting "," my name "," nickname "," my imaginary friend "," क्या होता है","क्या है","मतलब","अर्थ","उद्देश्य","सिद्धांत","समझाओ","समझाइए","समझाएं","मैं खुद","खुद कैसे","उदाहरण में कहा","जब लोग","जब कोई","वाक्य का अर्थ","मेरा काल्पनिक","बातचीत करना","चर्चा करना","बिना बदले","का मतलब","ke baare mein","ka matlab","kya hai","kya hota","kaise kaam","khud","meaning","purpose","explain","samjhao"," discuss "," discussing ","jab log","phrase","example tha","mera naam","nickname","greeting","sirf baat","bas baat"}))f|=META;
 if(any(z,{" enable "," enabled "," disable "," disabled "," activate "," activated "," deactivate "," switch "," switched "," toggle "," turn "," on state"," off state"," turn on "," turn off "," put "," make sure ","on kar","off kar","band kar","chalu kar","enable kar","disable kar","activate kar","deactivate kar","enabled set","चालू","बंद","ऑन","ऑफ","सक्रिय","निष्क्रिय","करके रख","अक्षम"}))f|=TOGGLE;
 if(any(z,{" wi fi "," wifi "," bluetooth "," hotspot "," mobile data "," mobile internet "," flight mode "," airplane mode "," rotation lock "," auto rotate "," night light "," dark mode "," dark theme "," eye comfort "," eye comfort shield "," battery saver "," battery protection "," data saver "," data saving "," nfc "," dnd "," location "," screen recording "," screen recorder "," screen lock "," silent mode "," vibration "," flashlight "," torch "," quick share "," gps "," reading mode "," always on display "," call forwarding "," wifi calling "," wi fi calling ","वाई फाई","ब्लूटूथ","हॉटस्पॉट","मोबाइल डेटा","मोबाइल इंटरनेट","फ्लाइट मोड","एयरप्लेन मोड","रोटेशन","नाइट लाइट","डार्क","आंख आराम","बैटरी सेवर","बैटरी सुरक्षा","डेटा सेवर","डेटा सेविंग","एनएफसी","लोकेशन","स्क्रीन रिकॉर्ड","स्क्रीन लॉक","साइलेंट","वाइब्रेशन","कंपन","टॉर्च","क्विक शेयर","आई कम्फर्ट","ऑटो रोटेट","ऑलवेज ऑन डिस्प्ले","बैटरी सेटिंग","ऐप अनुमतियां","भाषा सेटिंग","स्क्रीन टाइमआउट","फॉन्ट आकार","वॉलपेपर","नोटिफिकेशन","ब्राइटनेस"}))f|=SETTING;
 if(any(z,{" open "," launch "," start "," bring up "," bring the "," to the front"," foreground "," take me into"," pull up "," go to "," show me "," navigate to "," खोल","शुरू","सामने","ले चल","खोलना","खोलिए","khol","launch","start kar","open kar","le chalo","foreground mein","app mein le","app par jao","app khol","app start","naam ka app","सामने लाएं","ऐप पर जाओ"}))f|=LAUNCH;
 if(any(z,{" app "," application "," calendar "," clock "," camera "," calculator "," contacts "," gallery "," files "," photos "," messages "," notes "," voice recorder "," youtube "," whatsapp "," chrome "," samsung internet "," samsung notes "," google maps "," my files "," gmail "," music "," weather "," downloads "," settings "," browser "," drive "," spotify "," play store "," maps "," phone app "," wallet "," calculator ","ऐप","एप्लीकेशन","कैलेंडर","घड़ी","कैमरा","कैलकुलेटर","संपर्क","गैलरी","फाइल","मैसेज","संदेश","नोट्स","रिकॉर्डर","यूट्यूब","व्हाट्सऐप","क्रोम","मैप्स","माय फाइल्स","जीमेल","मौसम","संगीत","डाउनलोड","सेटिंग","ब्राउजर","मैप","ड्राइव","स्पॉटिफाई","प्ले स्टोर"}))f|=APP;
 if(any(z,{" alarm "," timer "," countdown "," remind "," reminder "," calendar event "," appointment "," meeting "," अलार्म","टाइमर","काउंटडाउन","याद दिला","रिमाइंडर","मीटिंग","कार्यक्रम","अपॉइंटमेंट","टास्क","alarm","reminder","timer","countdown"}))f|=SCHEDULE;
 if(any(z,{" set "," create "," add "," put "," start "," remind me "," schedule "," arrange "," make "," create contact "," launch "," alarm laga","reminder laga","reminder daal","timer set","laga do","laga dena","लगाओ","लगा दीजिए","लगा दो","सेट","याद दिला","रिमाइंडर डाल","बना","शुरू"}))f|=SCHEDVERB;
 if(any(z,{" at "," pm "," am "," minutes "," minute "," hours "," hour "," morning "," evening "," tomorrow "," today ","every day"," weekday "," next "," बजे","मिनट","घंटे","सुबह","शाम","दोपहर","कल","आज","सात","आठ","नौ","दस","पांच","छह","चार","तीन","दो","एक","baje","minute","subah","shaam","kal","aaj"}))f|=TIME;
 for(unsigned char c:s)if(c>='0'&&c<='9'){f|=TIME;break;}
 if(any(z,{" increase "," decrease "," lower "," raise "," adjust "," reduce "," turn up "," turn down "," mute "," unmute "," set ","कम कर","बढ़ा","बढ़ाओ","घटा","सेट","म्यूट","अनम्यूट","kam kar","badha","ghata","adjust","mute","set kar"}))f|=ADJUST;
 if(any(z,{" brightness "," volume "," sound level "," screen brightness "," ring volume "," media volume "," notification volume ","वॉल्यूम","ब्राइटनेस","आवाज","ध्वनि","चमक"}))f|=LEVEL;
 if(any(z,{" call "," dial "," message "," text "," whatsapp "," email "," send "," फोन करो","कॉल","मैसेज","संदेश","ईमेल","वॉट्सऐप","व्हाट्सऐप","ko call","ko message","ko phone","bhejo","भेजो"}))f|=CONTACT;
 // Explicit recipient wording rather than a generic contact verb; digit phone numbers also qualify.
 if(any(z,{" call my "," call mom "," call dad "," call the "," call contact "," dial "," message to "," text to "," send a message to "," send message to "," email to "," send email to "," whatsapp to ","को कॉल","को फोन","को संदेश","को मैसेज","को ईमेल","ko call","ko phone","ko message","ko email","ko whatsapp","contact named","contact called"," create contact "," add contact ","नाम का संपर्क","संपर्क बनाओ"}))f|=RECIPIENT;
 {
   static const regex direct(R"((^| )(call|dial|phone|text|message) (?!someone\b|somebody\b|anyone\b|it\b|this\b|that\b|whatever\b|a\b|an\b|the\b|my\b)[a-z0-9][a-z0-9]{1,30}( |$))");
   if(regex_search(z,direct))f|=DIRECT_RECIPIENT;
 }
 if(any(z,{" save a note "," write a note "," add a note "," create a note "," note down "," save note "," note that ","नोट लिख","नोट बना","नोट सेव","नोट कर","notepad","note down","note bana","note save"}))f|=DOCUMENT;
 if(any(z,{" saying "," that "," titled "," about "," with text "," with content "," saying "," titled "," remind me to "," reminder to "," event with "," task ","लिखकर","याद दिलाना","के लिए रिमाइंडर","के बारे में","नाम से","naam se"}))f|=CONTENT;
 if(any(z,{" phone "," handset "," device "," phone pe","फोन","हैंडसेट","डिवाइस","mobile"}))f|=PHONE;
 
 // Explicit domain cues for carefully calibrated non-action repairs. Strong positive coding intent
 // outranks embedded search/device topics, and math requires a calculation request.
 if(any(z,{" code "," coding "," source "," program "," programming "," script "," function "," implementation "," python "," java "," kotlin "," javascript "," typescript "," rust "," swift "," ruby "," php "," sql "," go "," lua "," dart "," bash "," scala "," compile ","코ड","कोड","प्रोग्राम","फंक्शन","इम्प्लीमेंटेशन","पायथन","जावा","कोटलिन","डिबग","प्रोग्रामिंग"})||any(s,{"c++","c#","सी प्लस प्लस"}))f|=CODETERM;
 if(any(z,{" write "," generate "," implement "," implementing "," provide "," create "," build "," refactor "," debug "," fix "," compile "," source code "," sample code "," code sample "," program "," function "," source file "," executable ","लिख","बनाओ","बनाएं","कोड चाहिए","कोड दो","स्रोत","फंक्शन","प्रोग्राम","संशोधित","त्रुटि ठीक","likho","likh","banao","code do","code chahiye","source code","generate karo","implement karo","program do"}))f|=CODEREQ;
 if(any(z,{" internet "," online "," web "," website "," browser "," search engine "," official source "," live "," current "," latest "," newest "," recent "," today "," publicly "," इंटरनेट","ऑनलाइन","वेब","वेबसाइट","आधिकारिक स्रोत","नवीनतम","ताज़ा","ताजा","वर्तमान","आज","हालिया","website se","internet se","web se","online source","latest","recent","current"}))f|=WEBTERM;
 if(any(z,{" search "," look up "," lookup "," find "," retrieve "," fetch "," verify "," check "," confirm "," pull "," get "," search for ","खोज","ढूंढ","ढूँढ","जांच","जाँच","पता","सत्यापित","निकाल","search karo","verify karo","check karo","pata karo","dhoondh","dhundh","find karo","lookup","dekhna","dekh kar"}))f|=WEBREQ;
 if(any(z,{" calculate "," compute "," evaluate "," solve "," convert "," add "," subtract "," multiply "," multiplied "," divided "," divide "," remainder "," sum of "," product "," difference "," percent "," percentage "," square root "," cube root "," squared "," perimeter "," area "," quotient "," equation "," integral "," derivative "," how many "," how much ","plus","minus","गणना","गुणा","भाग","भागफल","जोड़","योग","घटा","अंतर","प्रतिशत","वर्गमूल","परिमाप","क्षेत्रफल","समीकरण","हल","मान निकाल","कितना","कितने","multiply karo","divide karo","plus","minus","sum","difference","kitna","kitne","solve karo","calculate karo","convert karo","square root"}))f|=MATHREQ;
 if(any(z,{" one "," two "," three "," four "," five "," six "," seven "," eight "," nine "," ten "," eleven "," twelve "," forty "," fifty "," sixty "," seventy "," eighty "," ninety "," hundred "," thousand "," numeric "," number "," centimeter"," meter "," kilometer"," grams "," kilograms ","एक","दो","तीन","चार","पांच","छह","सात","आठ","नौ","दस","बीस","तीस","चालीस","पचास","सौ","हजार","किलोमीटर","मीटर","सेंटीमीटर","ग्राम","किलो","saat","teen","do sankhya","dus","bees","number","meter","centimeter","kilometer"}))f|=NUMBER;
 for(unsigned char c:s)if(c>='0'&&c<='9'){f|=NUMBER;break;}
 if(any(z,{" what "," why "," how "," definition "," concept "," meaning "," explain "," about "," discuss "," क्या ","क्यों","कैसे","अर्थ","मतलब","समझ","kya","kyun","kaise","concept","meaning","why"}))f|=QUERY;
 if(any(z,{" lower the "," turn down "," turn the "," dim the "," i would like "," i'd like "," i want ","reduce","decrease","raise","increase","बढ़ा","घटा","चमक","रोशनी","kam kar","badha","thodi kam"}))f|=ADJUST;
 if(any(z,{" media volume "," notification volume "," ringtone "," screen light "," display brightness ","रोशनी","चमक","आवाज","ब्राइटनेस","वॉल्यूम"}))f|=LEVEL;
 if(any(z,{" would like a timer","i'd like a timer","need a timer"," timer for "," create a reminder "," make an alarm "," want an alarm "," set an alarm "," set a timer ","टाइमर चाहिए","अलार्म चाहिए","रिमाइंडर चाहिए","timer chahiye","alarm chahiye","reminder chahiye"}))f|=SCHEDVERB|SCHEDULE;
 if(any(z,{" twelve "," thirteen "," fourteen "," fifteen "," sixteen "," seventeen "," eighteen "," nineteen "," twenty "," thirty "," forty "," fifty "," twelve minutes ","twenty minutes","बारह","तेरह","चौदह","पंद्रह","सोलह","सत्रह","अठारह","उन्नीस","बीस","तीस","चालीस","पचास","बजकर","साढ़े","पौने","सवा","barah","gyarah","saat","paanch","das","bees","bajkar"}))f|=TIME;
 if(any(z,{" into a real "," into a living ","into a horse","into a cat","into an animal","without a power source","no energy source","not identified","whose name i cannot","without any power","unknown recipient","missing recipient","asr garbled","not a complete instruction","did not finish","not a complete","असली जानवर","जीवित","बिना बिजली","बिना पावर","जिसका नाम नहीं","क्या बताना","पूरा नहीं","नाम नहीं","बिना नाम","naam nahi","power ke bina","bina power","living animal","living cat","poora bol nahi","kisko call","half spoken"}))f|=INCOMPLETE;
 
 if(any(z,{" write "," generate "," implement "," implementing "," provide "," refactor "," debug "," fix "," compile "," build "," source code "," code sample "," sample code "," source file "," executable "," mock function "," working function ","कोड लिख","कोड बन","कोड दी","कोड चाहिए","कोड दो","स्रोत कोड","प्रोग्राम लिख","प्रोग्राम बन","फंक्शन लिख","फंक्शन बन","संशोधित","त्रुटि ठीक","likho","likh do","banao","code do","code chahiye","source code","generate karo","implement karo","program do","function banao"}))f|=CODESTRONG;
 if(any(z,{" search online"," online search"," search the web"," search the internet"," look up "," lookup "," web lookup"," web search"," online source"," official website"," official source"," internet search"," website se"," web se"," internet se"," online check"," online verify","ऑनलाइन खोज","वेब खोज","इंटरनेट पर खोज","वेबसाइट से","आधिकारिक वेबसाइट","आधिकारिक स्रोत","इंटरनेट से","ऑनलाइन जांच","ऑनलाइन देख","इंटरनेट पर देख","web par search","online search","internet se check","website par check"}))f|=WEBSTRONG;
 // Symbolic math expressions, independent of numeric words.
 for(size_t i=0;i<s.size();i++)if(isdigit((unsigned char)s[i])){size_t j=i+1;while(j<s.size()&&(isdigit((unsigned char)s[j])||s[j]==' '))j++;if(j<s.size()&&(s[j]=='+'||s[j]=='-'||s[j]=='*'||s[j]=='/'||s[j]=='x'||s[j]=='%')){f|=MATHREQ;break;}}
 if(s.find("×")!=string::npos||s.find("÷")!=string::npos||s.find("√")!=string::npos||s.find("−")!=string::npos)f|=MATHREQ;
 // Context fields are synthetic neutral annotations. Do not use their markers or labels for any decision.
 return f;
}

// Resolve conditional recipient cue after merging all fields. This is exactly the
// original canonical behavior, preserving final META exclusion regardless of segment order.
unsigned normalizeFlags(unsigned f){
 if((f&DIRECT_RECIPIENT)&&(f&CONTACT)&&!(f&META))f|=RECIPIENT;
 return f&~DIRECT_RECIPIENT;
}
int domain(unsigned f){
 bool c=(f&CODETERM)&&(f&CODESTRONG);
 bool w=(f&WEBTERM)&&(f&WEBREQ);
 bool m=(f&MATHREQ)&&(f&NUMBER);
 // Explicit code-generation language, rather than a word merely discussed; avoid rescuing pure conceptual chatter.
 if(c)return 4;
 if(w && (!(f&META)||(f&WEBSTRONG)))return 2;
 if(m)return 3;
 return -1;
}
int applyGate(unsigned f,const array<double,7>&s,const GateConfig&g){
 int raw=max_element(s.begin(),s.begin()+6)-s.begin();
 double other=-1e100;int runner=-1;
 for(int i=0;i<6;i++)if(i!=1&&s[i]>other){other=s[i];runner=i;}
 double margin=s[1]-other;double head=s[6];int d=domain(f);
 if(raw==1){
  // Real quoted/negated language is not an instruction; keep a genuine coding/web example separate.
  if(f&(META|NEG))return d==4||d==2||d==3?d:(g.metaChat?0:5);
  if((f&(IMPOSSIBLE|INCOMPLETE))&&g.blockImpossible)return 5;
  if(positive(f)&&margin>=g.accept&&head>=g.head)return 1;
  // Rescue clear non-action alternatives only if calibration enables them, otherwise abstain.
  if(g.repair>0&&d>=0&&s[raw]-s[d]<=g.repair)return d;
  return 5;
 }
 // Explicit impossible/missing intent, not generic filler. Do not replace a demonstrated code/math request.
 if((f&(IMPOSSIBLE|INCOMPLETE))&&g.blockImpossible&&raw!=4&&raw!=3&&d!=4&&d!=3)return 5;
 if((raw==0||raw==5)&&!(f&(META|NEG|IMPOSSIBLE|INCOMPLETE))&&positive(f)&&margin>=g.recover&&head>=g.head)return 1;
 if(g.repair>0&&d>=0&&d!=raw&&s[raw]-s[d]<=g.repair)return d;
 return raw;
}
using Weight=array<float,7>;
struct Model{
 unordered_map<string,int> map;
 vector<Weight> w;
 Weight bias{};
 vector<unsigned> seen;
 unsigned stamp=0;
 Model(){
   ifstream f("v10_weights.tsv"); string line;
   while(getline(f,line)){
     auto pos=line.find('\t');if(pos==string::npos)throw runtime_error("bad weight line");
     string key=line.substr(0,pos);istringstream ss(line.substr(pos+1));Weight a{};for(auto &x:a)if(!(ss>>x))throw runtime_error("bad weight");
     if(key=="BIAS"){bias=a;continue;}
     map.emplace(key,(int)w.size()); w.push_back(a);
   }
   if(w.empty())throw runtime_error("empty model");seen.resize(w.size());
 }
 int id(const string&s)const{auto it=map.find(s);return it==map.end()?-1:it->second;}
 static vector<string> tokens(const string&s){
   vector<string> toks; string t;bool numeric=false;
   for(unsigned char c:s){
    if(c>127 || (c>='a'&&c<='z') || (c>='0'&&c<='9')){
      if(c>='0'&&c<='9'){if(!numeric)t+='#';numeric=true;}
      else{t+=(char)c;numeric=false;}
    }else{if(!t.empty()){toks.push_back(t);t.clear();}numeric=false;}
   }
   if(!t.empty())toks.push_back(t);return toks;
 }
 struct Segment { vector<int> ids; string first,last; unsigned cues=0; array<double,7> sum{}; };
 Segment segment(const string&s){
   auto t=tokens(s);Segment x;
   if(!t.empty()){x.first=t.front();x.last=t.back();}
   for(size_t i=0;i<t.size();i++){int a=id("w:"+t[i]);if(a>=0)x.ids.push_back(a);if(i){a=id("b:"+t[i-1]+"|"+t[i]);if(a>=0)x.ids.push_back(a);}}
   for(const auto& word:t){
      string q="^"+word+"$";vector<size_t> positions;
      for(size_t k=0;k<q.size();k++)if(((unsigned char)q[k]&0xc0)!=0x80)positions.push_back(k);
      positions.push_back(q.size());
      for(size_t n:{3,4})for(size_t j=0;j+n<positions.size();j++){
       int c=id("c:"+q.substr(positions[j],positions[j+n]-positions[j]));if(c>=0)x.ids.push_back(c);
      }
   }
   sort(x.ids.begin(),x.ids.end());x.ids.erase(unique(x.ids.begin(),x.ids.end()),x.ids.end());for(int i:x.ids)for(int j=0;j<7;j++)x.sum[j]+=w[i][j];x.cues=flags(s);
   return x;
 }
 int boundary(const Segment&a,const Segment&b){return a.last.empty()||b.first.empty()?-1:id("b:"+a.last+"|"+b.first);}
 array<double,7> contextSum{};unsigned contextCues=0;
 void setContext(const array<const Segment*,3>&s,const array<int,2>&cross){
   if(++stamp==0){fill(seen.begin(),seen.end(),0);stamp=1;}
   contextSum.fill(0);contextCues=0;
   auto add=[&](int idx){if(idx<0||seen[idx]==stamp)return;seen[idx]=stamp;auto &a=w[idx];for(int i=0;i<7;i++)contextSum[i]+=a[i];};
   for(auto q:s){for(int idx:q->ids)add(idx);contextCues|=q->cues;}
   for(int idx:cross)add(idx);
 }
 pair<array<double,7>,unsigned> composedScores(const Segment&base,int boundary){
   // Exact binary-feature union: independently sum base & the complete context tuple,
   // subtract feature weights that occur in both; add any cross-boundary bigram once.
   // Per-case score still computed independently, not a repeated/cached class prediction.
   array<double,7> score{};
   for(int i=0;i<7;i++)score[i]=bias[i]+base.sum[i]+contextSum[i];
   for(int idx:base.ids)if(seen[idx]==stamp){auto&a=w[idx];for(int i=0;i<7;i++)score[i]-=a[i];}
   if(boundary>=0&&seen[boundary]!=stamp&&!binary_search(base.ids.begin(),base.ids.end(),boundary)){auto&a=w[boundary];for(int i=0;i<7;i++)score[i]+=a[i];}
   return {score,normalizeFlags(base.cues|contextCues)};
 }
 pair<array<double,7>,unsigned> canonicalScores(const string&text){
   auto s=segment(text);array<double,7> score{};for(int i=0;i<7;i++)score[i]=bias[i];
   for(auto i:s.ids)for(int j=0;j<7;j++)score[j]+=w[i][j];
   return {score,normalizeFlags(s.cues)};
 }
 pair<int,int> canonical(const string&text){
   auto s=segment(text); array<double,7> score{}; for(int i=0;i<7;i++)score[i]=bias[i];
   for(auto i:s.ids)for(int j=0;j<7;j++)score[j]+=w[i][j];
   int raw=max_element(score.begin(),score.begin()+6)-score.begin();return {raw,applyGate(normalizeFlags(s.cues),score,gate)};
 }
};
vector<string> readlines(const string&file){ifstream f(file);if(!f)throw runtime_error("missing "+file);vector<string> v;string s;while(getline(f,s))if(!s.empty())v.push_back(s);return v;}
string esc(const string&s){string r="\"";for(char c:s){if(c=='"'||c=='\\')r+='\\';if(c=='\n')r+="\\n";else r+=c;}return r+'"';}
using Matrix=array<array<I,6>,3>;
void matrix(ostream&o,const Matrix&m){o<<'[';for(int i=0;i<3;i++){if(i)o<<',';o<<'[';for(int j=0;j<6;j++){if(j)o<<',';o<<m[i][j];}o<<']';}o<<']';}
void save(const string&file,I count,const Matrix&raw,const Matrix&guarded,I canonicalChecks,double computeSeconds){
 string temp=file+".tmp";ofstream o(temp);o<<count<<' '<<canonicalChecks<<' '<<computeSeconds<<'\n';for(auto&m:{raw,guarded})for(auto row:m)for(I x:row)o<<x<<' ';o<<'\n';o.close();fs::rename(temp,file);
}
void saveJSON(const string&path,int label,I count,const Matrix&raw,const Matrix&guarded,I checks,double seconds){
 string temp=path+".tmp";ofstream o(temp);o<<"{\"label\":"<<esc(labels[label])<<",\"completed\":"<<count<<",\"target\":3000000000,\"rawByLanguage\":";matrix(o,raw);o<<",\"guardedByLanguage\":";matrix(o,guarded);o<<",\"canonicalChecks\":"<<checks<<",\"computeSeconds\":"<<seconds<<"}\n";o.close();fs::rename(temp,path);
}
int main(int argc,char**argv){
 {ifstream cfg("v10_gate_config.tsv");int mc,bl;if(!(cfg>>gate.accept>>gate.head>>gate.recover>>gate.repair>>mc>>bl))throw runtime_error("missing frozen gate");gate.metaChat=mc;gate.blockImpossible=bl;}
 if(argc<2)throw runtime_error("usage v10_benchmark LABEL [max rows this invocation]");
 string name=argv[1];int label=find(labels.begin(),labels.end(),name)-labels.begin();if(label>=6)throw runtime_error("invalid label");
 I maxRows=argc>=3?stoull(argv[2]):3000000000;
 const I targets[]={1000000000,1000000000,1000000000};
 I count=0,checks=0;double seconds=0;Matrix raw{},guarded{};
 string prefix="v10_"+name;fs::create_directories("v10_checkpoints");prefix="v10_checkpoints/"+prefix;
 if(fs::exists(prefix+".state")){ifstream f(prefix+".state");f>>count>>checks>>seconds;for(auto*m:{&raw,&guarded})for(auto&row:*m)for(auto&j:row)f>>j;if(!f)throw runtime_error("invalid checkpoint");}
 I initial=count;auto start=chrono::steady_clock::now();
 ofstream errors(prefix+".samples.jsonl",ios::app);
 Model model; 
 for(int lang=0;lang<3 && count-initial<maxRows;lang++){
   I offset=lang==0?0:lang==1?targets[0]:targets[0]+targets[1];if(count>=offset+targets[lang])continue;
   auto seeds=readlines("v10_seeds_"+name+"_"+langs[lang]+".txt");
   array<vector<string>,3> contexts;array<vector<Model::Segment>,3> segments;
   for(int j=0;j<3;j++){
     contexts[j]=readlines("v10_context_"+langs[lang]+"_"+to_string(j)+".txt");if(contexts[j].size()!=200)throw runtime_error("unexpected context pool");
     for(auto&x:contexts[j])segments[j].push_back(model.segment((j==0?"⟬":"")+x+(j==2?"⟭":"")));
   }
   vector<Model::Segment> base;for(auto&s:seeds)base.push_back(model.segment(s));const I n=base.size();
   // Exact word/bigram boundaries for concatenation with ASCII-space delimiters.
   vector<array<int,200>> b1(n);array<array<int,200>,200> b2,b3;
   for(I i=0;i<n;i++)for(int j=0;j<200;j++)b1[i][j]=model.boundary(base[i],segments[0][j]);
   for(int i=0;i<200;i++)for(int j=0;j<200;j++){b2[i][j]=model.boundary(segments[0][i],segments[1][j]);b3[i][j]=model.boundary(segments[1][i],segments[2][j]);}
   I from=count-offset;I end=min(targets[lang],from+maxRows-(count-initial));int sampleErrors=0;I lastContext=~I(0);
   for(I i=from;i<end;i++){
     I b=i%n, c=i/n;int x=c%200,y=(c/200)%200,z=(c/40000)%200;if(c>=8000000)throw runtime_error("context exhaustion");
     if(c!=lastContext){model.setContext({&segments[0][x],&segments[1][y],&segments[2][z]},{b2[x][y],b3[y][z]});lastContext=c;}
     auto computed=model.composedScores(base[b],b1[b][x]);const auto&score=computed.first;int rawClass=max_element(score.begin(),score.begin()+6)-score.begin();pair<int,int> got={rawClass,applyGate(computed.second,score,gate)};
     raw[lang][got.first]++;guarded[lang][got.second]++;count++;
     // Validate optimized feature composition against independently tokenized full strings.
     // For each shard, first 100 plus every 10000th case; full string evaluated both ways, results must match.
     bool audit=(i<100||i%10000==0);
     bool err=(got.second!=label||got.first!=label);
     if(audit||(err&&sampleErrors<100)||(i<3)){
       string text=seeds[b]+" ⟬"+contexts[0][x]+" | "+contexts[1][y]+" | "+contexts[2][z]+"⟭";
       if(audit){auto full=model.canonical(text);auto exact=model.canonicalScores(text);bool numericMismatch=false;for(int q=0;q<7;q++)if(abs(exact.first[q]-score[q])>1e-8)numericMismatch=true;if(exact.second!=computed.second || numericMismatch || full!=got){cerr<<"canonical mismatch at "<<name<<"/"<<langs[lang]<<"/"<<i<<" raw "<<got.first<<"/"<<full.first<<" guard "<<got.second<<"/"<<full.second<<" "<<text<<endl;throw runtime_error("inference mismatch");}checks++;}
       if((err&&sampleErrors<100)||i<3){errors<<"{\"index\":"<<i<<",\"language\":"<<esc(langs[lang])<<",\"expected\":"<<esc(name)<<",\"raw\":"<<esc(labels[got.first])<<",\"route\":"<<esc(labels[got.second])<<",\"text\":"<<esc(text)<<"}\n";if(err)sampleErrors++;}
     }
     if(count%100000==0 || i+1==end){
       double elapsed=seconds+chrono::duration<double>(chrono::steady_clock::now()-start).count();
       errors.flush();save(prefix+".state",count,raw,guarded,checks,elapsed);saveJSON(prefix+".json",label,count,raw,guarded,checks,elapsed);
       if(count%1000000==0||i+1==end)cout<<name<<" "<<count<<" /3000000000, checks "<<checks<<", elapsed "<<elapsed<<" s"<<endl;
     }
   }
 }
 I total=0;for(auto&a:raw)for(I x:a)total+=x;if(total!=count)throw runtime_error("raw count mismatch");
 total=0;for(auto&a:guarded)for(I x:a)total+=x;if(total!=count)throw runtime_error("guard count mismatch");
}
