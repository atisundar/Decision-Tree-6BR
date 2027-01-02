#define main benchmark_program_main
#include "v11_benchmark.cpp"
#undef main
struct Metric {GateConfig g;I n=0,correct=0,tp=0,fp=0,fn=0;double accuracy()const{return (double)correct/n;}double precision()const{return tp+fp?(double)tp/(tp+fp):0;}double recall()const{return tp+fn?(double)tp/(tp+fn):0;}};
int main(){
 Model m;ifstream in("v11_dev.tsv");if(!in)throw runtime_error("dev not found");
 vector<Metric> v;for(double a:{0.,.15,.4})for(double h:{-.35,0.,.2,.4,.7})for(double r:{999.,-.04,-.12})for(double d:{0.,.15,.4})v.push_back(Metric{GateConfig{a,h,r,d,true,true}});
 string line;while(getline(in,line)){auto i=line.find('\t');int y=stoi(line.substr(0,i));auto a=m.canonicalScores(line.substr(i+1));for(auto&c:v){int p=applyGate(a.second,a.first,c.g);c.n++;c.correct+=p==y;c.tp+=p==1&&y==1;c.fp+=p==1&&y!=1;c.fn+=p!=1&&y==1;}}
 int best=-1,tierbest=-1;double bestscore=-1.;ofstream f("v11_gate_calibration.json");f<<"{\"source\":\"family-disjoint prior-version development rows, not V11 holdout\",\"candidates\":[";
 for(int i=0;i<(int)v.size();i++){auto &c=v[i];int tier=c.precision()>=.999&&c.recall()>=.8?3:c.precision()>=.995&&c.recall()>=.65?2:c.recall()>=.5?1:0;double score=.5*c.accuracy()+.3*c.precision()+.2*c.recall();if(tier>tierbest||(tier==tierbest&&score>bestscore)){best=i;tierbest=tier;bestscore=score;}if(i)f<<',';f<<"{\"accept\":"<<c.g.accept<<",\"head\":"<<c.g.head<<",\"recover\":"<<c.g.recover<<",\"repair\":"<<c.g.repair<<",\"count\":"<<c.n<<",\"accuracy\":"<<c.accuracy()<<",\"action_precision\":"<<c.precision()<<",\"action_recall\":"<<c.recall()<<",\"false_actions\":"<<c.fp<<"}";}
 auto&c=v.at(best);ofstream cfg("v11_gate_config.tsv");cfg<<c.g.accept<<'\t'<<c.g.head<<'\t'<<c.g.recover<<'\t'<<c.g.repair<<"\t1\t1\n";f<<"],\"selected_index\":"<<best<<"}\n";cout<<"V11 calibrated dev "<<c.n<<" correct "<<c.correct<<" precision "<<c.precision()<<" recall "<<c.recall()<<" false actions "<<c.fp<<endl;
}
