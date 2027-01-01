#define main benchmark_program_main
#include "v10_benchmark.cpp"
#undef main
struct Metric{GateConfig g;I correct=0,tp=0,fp=0,fn=0,n=0,nat=0,nc=0,nfp=0,ntp=0,nfn=0;double acc()const{return (double)correct/n;}double precision()const{return tp+fp?(double)tp/(tp+fp):0;}double recall()const{return tp+fn?(double)tp/(tp+fn):0;}double naturalAcc()const{return nat?(double)nc/nat:0;}};
int main(){
 Model m;ifstream in("v10_calibration.tsv");if(!in)throw runtime_error("missing prior dev calibration");
 vector<Metric> candidates;
 for(double a:{0.0,.15,.4})for(double h:{-.35,0.0,.2,.4,.7,1.0})for(double r:{999.0,-.04,-.12})for(double d:{0.0,.15,.4,.8})candidates.push_back(Metric{GateConfig{a,h,r,d,true,true}});
 Metric raw;string line;
 while(getline(in,line)){
  if(line.empty())continue;size_t a=line.find('\t'), b=line.find('\t',a+1);int y=stoi(line.substr(0,a));bool natural=line.substr(a+1,b-a-1)=="N";string s=line.substr(b+1);auto f=m.canonicalScores(s);
  int rawClass=max_element(f.first.begin(),f.first.begin()+6)-f.first.begin();
  auto upd=[&](Metric&x,int p){x.n++;x.correct+=p==y;x.tp+=y==1&&p==1;x.fp+=y!=1&&p==1;x.fn+=y==1&&p!=1;if(natural){x.nat++;x.nc+=p==y;x.nfp+=y!=1&&p==1;x.ntp+=y==1&&p==1;x.nfn+=y==1&&p!=1;}};
  upd(raw,rawClass);for(auto&c:candidates)upd(c,applyGate(f.second,f.first,c.g));
 }
 int best=-1,tierbest=-1;double scorebest=-1e100;
 ofstream o("v10_gate_calibration.json");o<<"{\"source\":\"prior V9 development and 90 prior natural challenge cases, excluded from training\",\"raw\":{\"count\":"<<raw.n<<",\"accuracy\":"<<raw.acc()<<",\"action_precision\":"<<raw.precision()<<",\"action_recall\":"<<raw.recall()<<",\"action_fp\":"<<raw.fp<<",\"natural_accuracy\":"<<raw.naturalAcc()<<",\"natural_false_action\":"<<raw.nfp<<"},\"candidates\":[";
 for(int i=0;i<(int)candidates.size();i++){
  auto&c=candidates[i];double p=c.precision(),r=c.recall();
  int tier=p>=.999&&r>=.8&&c.nfp==0?4:p>=.999&&r>=.7&&c.nfp<=1?3:p>=.995&&r>=.65&&c.nfp<=1?2:r>=.50?1:0;
  double score=.35*c.acc()+.25*p+.20*r+.20*c.naturalAcc()-.02*c.nfp;
  if(tier>tierbest||(tier==tierbest&&score>scorebest)){best=i;tierbest=tier;scorebest=score;}
  if(i)o<<',';o<<"{\"accept\":"<<c.g.accept<<",\"head\":"<<c.g.head<<",\"recover\":"<<c.g.recover<<",\"repair\":"<<c.g.repair<<",\"count\":"<<c.n<<",\"accuracy\":"<<c.acc()<<",\"action_precision\":"<<p<<",\"action_recall\":"<<r<<",\"action_tp\":"<<c.tp<<",\"action_fp\":"<<c.fp<<",\"action_fn\":"<<c.fn<<",\"natural_count\":"<<c.nat<<",\"natural_accuracy\":"<<c.naturalAcc()<<",\"natural_false_action\":"<<c.nfp<<",\"natural_action_tp\":"<<c.ntp<<",\"natural_action_fn\":"<<c.nfn<<"}";
 }
 auto&c=candidates.at(best);ofstream cfg("v10_gate_config.tsv");cfg<<c.g.accept<<'\t'<<c.g.head<<'\t'<<c.g.recover<<'\t'<<c.g.repair<<'\t'<<c.g.metaChat<<'\t'<<c.g.blockImpossible<<'\n';
 o<<"],\"selected_index\":"<<best<<",\"selected_tier\":"<<tierbest<<",\"score\":"<<scorebest<<"}\n";
 cout<<"DEV calibration count "<<c.n<<" raw "<<raw.acc()<<" guard "<<c.acc()<<" action precision "<<c.precision()<<" recall "<<c.recall()<<" FP "<<c.fp<<" natural "<<c.naturalAcc()<<" natural FP "<<c.nfp<<" gate params "<<c.g.accept<<' '<<c.g.head<<' '<<c.g.recover<<' '<<c.g.repair<<" tier "<<tierbest<<endl;
}
