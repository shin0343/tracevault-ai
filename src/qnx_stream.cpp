// Same-target transport for version 1 ASCII telemetry records.
#include <sys/neutrino.h>
#include <unistd.h>
#include <cstdint>
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <charconv>
#include <string_view>

struct Packet {
    uint32_t version;
    uint32_t size;
    char record[256];
};

static int receive_stream() {
    int channel = ChannelCreate(0);
    if (channel == -1) return 1;
    std::fprintf(stderr,"server pid=%d chid=%d\n",int(getpid()),channel);
    for (;;) {
        Packet packet{};
        struct _msg_info info{};
        int id = MsgReceive(channel,&packet,sizeof(packet),&info);
        if (id < 0) {
            if (errno == EINTR) continue;
            return 2;
        }
        if (!id) continue;
        if (info.srcmsglen != sizeof(packet) || packet.version != 1 || packet.size > sizeof(packet.record)) {
            MsgError(id,EINVAL);
            continue;
        }
        if (std::fwrite(packet.record,1,packet.size,stdout) != packet.size || std::fflush(stdout)) {
            MsgError(id,EIO);
            return 3;
        }
        if (MsgReply(id,0,nullptr,0) < 0) return 4;
        if (!packet.size) break;
    }
    return ChannelDestroy(channel) < 0;
}

static int send_stream(int pid,int chid) {
    int coid = ConnectAttach(0,pid,chid,_NTO_SIDE_CHANNEL,0);
    if (coid < 0) return 1;
    Packet packet{1,0,{}};
    do {
        bool line = std::fgets(packet.record,sizeof(packet.record),stdin) != nullptr;
        if (std::ferror(stdin)) return 2;
        packet.size = line ? std::strlen(packet.record) : 0;
        if (line && (!packet.size || packet.record[packet.size-1] != '\n')) return 3;
        uint64_t timeout = 5000000000ULL;
        if (TimerTimeout(CLOCK_MONOTONIC,_NTO_TIMEOUT_SEND|_NTO_TIMEOUT_REPLY,nullptr,&timeout,nullptr)<0 ||
            MsgSend(coid,&packet,sizeof(packet),nullptr,0)<0) return 4;
    } while (packet.size);
    return ConnectDetach(coid)<0;
}

int main(int argc,char** argv) {
    if (argc==2 && std::string_view(argv[1])=="receive") return receive_stream();
    if (argc==4 && std::string_view(argv[1])=="send") {
        int ids[2]{};
        for (int i=0;i<2;++i) {
            std::string_view s(argv[i+2]);
            auto result=std::from_chars(s.data(),s.data()+s.size(),ids[i]);
            if (result.ec!=std::errc() || result.ptr!=s.data()+s.size() || ids[i]<0) return 2;
        }
        return send_stream(ids[0],ids[1]);
    }
    std::fprintf(stderr,"usage: qnx_stream receive | qnx_stream send PID CHID\n");
    return 2;
}
