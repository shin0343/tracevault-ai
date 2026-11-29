#include "queue.hpp"
#include <thread>
int main() {
    Queue<int,8,2> q;
    int value;
    for (int j=0;j<20;++j) {
        for (int i=0;i<6;++i) if (!q.push(i)) return 1;
        if (q.push(6) || !q.push(6,true) || !q.push(7,true) || q.push(8,true)) return 2;
        for (int i=0;i<8;++i) if (!q.pop(value) || i!=value) return 3;
        if (q.pop(value)) return 4;
    }
    std::thread producer([&] { for (int i=0;i<100000;++i) while (!q.push(i)) std::this_thread::yield(); });
    for (int i=0;i<100000;++i) {
        while (!q.pop(value)) std::this_thread::yield();
        if (value!=i) std::terminate();
    }
    producer.join();
}
