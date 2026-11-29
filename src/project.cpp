// Target-side rank-one PCA. The host exports normalization and basis parameters.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>
#include <iostream>
#include <algorithm>
int main(int argc,char** argv) {
    if (argc != 7) {
        std::cerr << "usage: project MX MY SX SY SIGN SPE_LIMIT < capture.csv\n";
        return 2;
    }
    double params[6];
    for (int i=0;i<6;++i) {
        char* end;
        params[i]=std::strtod(argv[i+1],&end);
        if (end==argv[i+1] || *end || !std::isfinite(params[i])) return 2;
    }
    const auto [mx,my,sx,sy,sign,limit]=params;
    if (sx <= 0 || sy <= 0 || std::abs(sign)!=1 || limit<0) return 2;
    std::string line;
    if (!std::getline(std::cin,line) || line!="id,time_ns,latency_ns,x,y,probability") return 3;
    std::puts("id,pc1,spe,reconstructed_x,reconstructed_y,anomaly");
    while (std::getline(std::cin,line)) {
        if (std::count(line.begin(),line.end(),',')!=5) return 3;
        std::replace(line.begin(),line.end(),',',' ');
        std::istringstream row(line);
        long long id,time,lat;
        double x,y,p;
        if (!(row>>id>>time>>lat>>x>>y>>p) || !(row>>std::ws).eof() || id<0 || time<0 || lat<0 ||
            !std::isfinite(x) || !std::isfinite(y) || !std::isfinite(p) || p<0 || p>1) return 3;
        double a=(x-mx)/sx,b=(y-my)*sign/sy,pc=(a+b)/std::sqrt(2.),spe=(a-b)*(a-b)/2;
        if (!std::isfinite(pc) || !std::isfinite(spe)) return 3;
        std::printf("%lld,%.17g,%.17g,%.17g,%.17g,%d\n",id,pc,spe,mx+sx*pc/std::sqrt(2.),
                    my+sy*sign*pc/std::sqrt(2.),spe>limit);
    }
    return std::cin.bad() || std::fflush(stdout) || std::ferror(stdout);
}
