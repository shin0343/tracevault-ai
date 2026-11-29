#include "queue.hpp"
#include "weights.hpp"
#include <algorithm>
#include <vector>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <thread>
#ifdef __QNXNTO__
#include <sys/neutrino.h>
#include <sys/trace.h>
#endif

using Clock = std::chrono::steady_clock;
using namespace std::chrono_literals;
struct Event {
    int id;
    long long time_ns, latency_ns;
    double x, y, probability;
};

volatile std::sig_atomic_t request_fault = 0;
void trigger(int) { request_fault = 1; }

int main(int argc, char** argv) {
    if (argc != 5) {
        std::fprintf(stderr, "usage: workload COUNT SEED normal|delay|drift|compute|live capture|off\n");
        return 2;
    }
    int count, seed;
    try {
        auto parse = [](const std::string& value) {
            size_t end;
            int n = std::stoi(value, &end);
            if (end != value.size()) throw 0;
            return n;
        };
        count = parse(argv[1]);
        seed = parse(argv[2]);
    } catch (...) { return 2; }
    std::string scenario(argv[3]), mode(argv[4]);
    if (count < 1 || count > 10000000 || (mode != "capture" && mode != "off") ||
        (scenario != "delay" && scenario != "drift" && scenario != "compute" && scenario != "normal" && scenario != "live")) return 2;
    Queue<Event, 256, 16> queue;
    std::atomic<bool> done{false};
    auto writer = [&] {
        std::puts("id,time_ns,latency_ns,x,y,probability");
        for (;;) {
            bool stopping = done.load(std::memory_order_acquire);
            Event e;
            if (queue.pop(e))
                std::printf("%d,%lld,%lld,%.17g,%.17g,%.17g\n", e.id, e.time_ns, e.latency_ns, e.x, e.y, e.probability);
            else if (stopping) break;
            else std::this_thread::sleep_for(50us);
        }
    };
    std::thread worker;
    if (scenario == "live") std::signal(SIGUSR1, trigger);
    if (scenario == "live" || std::getenv("TRACEVAULT_STREAM"))
        std::setvbuf(stdout, nullptr, _IOLBF, 0);
    if (mode == "capture") worker = std::thread(writer);
    std::mt19937 rng(seed);
    std::uniform_real_distribution<double> signal(-1,1);
    int remaining = 0;
    auto start = Clock::now();
    // Optional measurement harness, allocated before entering the measured loop.
    std::vector<long long> samples;
    bool measure = std::getenv("TRACEVAULT_BENCH") != nullptr;
    if (measure) samples.reserve(count);
#ifdef __QNXNTO__
    const bool trace = std::getenv("TRACEVAULT_TRACE") != nullptr;
    bool trace_failed = false;
    auto mark = [&](int event, const char* edge, int id) {
        char message[96];
        std::snprintf(message, sizeof message, "TraceVault %s %s id=%d",
                      scenario.c_str(), edge, id);
        if (TraceEvent(_NTO_TRACE_INSERTUSRSTREVENT, event, message) == -1)
            trace_failed = true;
    };
#endif
    int dropped = 0;
    volatile double sink = 0;
    for (int i=0; i<count; ++i) {
        auto begin = Clock::now();
        bool inject = i >= count/2 && i < count/2+5;
        if (scenario == "live") {
            if (request_fault) { remaining = 5; request_fault = 0; }
            inject = remaining > 0;
            if (inject) --remaining;
        }
#ifdef __QNXNTO__
        if (trace && scenario != "normal" && scenario != "live") {
            if (i == count / 2) mark(_NTO_TRACE_USERFIRST + 1, "begin", i);
            if (i == count / 2 + 5) mark(_NTO_TRACE_USERFIRST + 2, "end", i);
        }
#endif
        double x=signal(rng), y=x*0.8+signal(rng)*0.1;
        if (inject && scenario == "drift") y += 2;
        if (inject && (scenario == "delay" || scenario == "live")) std::this_thread::sleep_for(2ms);
        if (inject && scenario == "compute")
            for (int j=0; j<40000; ++j) sink = std::sin(x+j);
        double p = 1/(1+std::exp(-(weights[0]*x+weights[1]*y+weights[2])));
        sink = p;
        auto finish = Clock::now();
        Event e{i, std::chrono::duration_cast<std::chrono::nanoseconds>(finish-start).count(),
                std::chrono::duration_cast<std::chrono::nanoseconds>(finish-begin).count(), x,y,p};
        if (mode == "capture" && !queue.push(e, e.latency_ns >= 500000)) ++dropped;
        if (measure)
            samples.push_back(std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-begin).count());
        std::this_thread::sleep_for(scenario == "live" ? 10ms : 100us);
    }
    done.store(true,std::memory_order_release);
    if (worker.joinable()) worker.join();
    if (measure) {
        auto at = samples.begin() + (count*99LL + 99)/100 - 1;
        std::nth_element(samples.begin(), at, samples.end());
        std::fprintf(stderr,"p99_ns=%lld ", *at);
    }
    std::fprintf(stderr,"generated=%d dropped=%d\n",count,dropped);
#ifdef __QNXNTO__
    if (trace_failed) {
        std::fprintf(stderr, "QNX user trace marker failed\n");
        return 1;
    }
#endif
    return std::fflush(stdout) == 0 && !std::ferror(stdout) ? 0 : 1;
}
