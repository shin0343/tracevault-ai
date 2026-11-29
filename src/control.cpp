#include <algorithm>
#include <charconv>
#include <chrono>
#include <cstring>
#include <iostream>
#include <pthread.h>
#include <sched.h>
#include <thread>
#include <vector>

namespace {
bool parse(const char* str,int& value){
    auto end=str+std::strlen(str);
    auto r=std::from_chars(str,end,value);
    return r.ec==std::errc() && r.ptr==end;
}
}
int main(int argc,char** argv){
    int samples=0, period_us=0, requested=0;
    if(argc<3||argc>4||!parse(argv[1],samples)||!parse(argv[2],period_us)||
       samples<1||samples>1000000||period_us<1||period_us>1000000||
       (argc==4 && !parse(argv[3],requested))){
        std::cerr<<"usage: control SAMPLES PERIOD_US [FIFO_PRIORITY]\n";return 2;
    }
    if(argc==4){
        sched_param desired{};desired.sched_priority=requested;
        int result=pthread_setschedparam(pthread_self(),SCHED_FIFO,&desired);
        if(result){std::cerr<<"cannot set FIFO priority: "<<std::strerror(result)<<'\n';return 1;}
    }
    int policy;sched_param actual{};
    if(pthread_getschedparam(pthread_self(),&policy,&actual))return 1;
    using clock=std::chrono::steady_clock;
    std::vector<long long> jitter(samples);
    auto deadline=clock::now();
    for(auto& late:jitter){
        deadline+=std::chrono::microseconds(period_us);
        std::this_thread::sleep_until(deadline);
        late=std::chrono::duration_cast<std::chrono::nanoseconds>(clock::now()-deadline).count();
    }
    auto max=*std::max_element(jitter.begin(),jitter.end());
    auto missed=std::count_if(jitter.begin(),jitter.end(),[&](auto ns){return ns>=period_us*1000LL;});
    auto p99=jitter.begin()+(samples*99LL+99)/100-1;
    std::nth_element(jitter.begin(),p99,jitter.end());
    std::cout<<"samples,period_us,sched_policy,priority,p99_late_ns,max_late_ns,period_misses\n"
             <<samples<<','<<period_us<<','<<policy<<','<<actual.sched_priority<<','<<*p99<<','<<max<<','<<missed<<'\n';
}
