#define main benchmark_program_main
#include "v10_benchmark.cpp"
#undef main
int main(){Model m;ifstream cfg("v10_gate_config.tsv");int mc,bl;if(!(cfg>>gate.accept>>gate.head>>gate.recover>>gate.repair>>mc>>bl))return 2;gate.metaChat=mc;gate.blockImpossible=bl;std::string s;while(std::getline(std::cin,s)){auto p=m.canonical(s);std::cout<<p.first<<' '<<p.second<<'\n';}return 0;}
