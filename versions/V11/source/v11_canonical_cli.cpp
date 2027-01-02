#define main benchmark_program_main
#include "v11_benchmark.cpp"
#undef main
int main(){ifstream cfg("v11_gate_config.tsv");int a,b;if(!(cfg>>gate.accept>>gate.head>>gate.recover>>gate.repair>>a>>b))return 2;gate.metaChat=a;gate.blockImpossible=b;Model m;string s;while(getline(cin,s)){auto r=m.canonical(s);cout<<labels.at(r.first)<<'\t'<<labels.at(r.second)<<'\n';}}
