// Run on a QNX target. Parent and child exchange a versioned request.
#include <sys/neutrino.h>
#include <sys/wait.h>
#include <unistd.h>
#include <cstdio>
#include <cstdint>
int main() {
    int channel = ChannelCreate(0);
    if (channel < 0) return 1;
    pid_t server = getpid(), child = fork();
    if (child < 0) return 2;
    if (!child) {
        int connection = ConnectAttach(0, server, channel, _NTO_SIDE_CHANNEL, 0);
        uint32_t request = 0x54560001, reply = 0;
        int status = MsgSend(connection, &request, sizeof request, &reply, sizeof reply);
        _exit(status == 0 && reply == request+1 ? 0 : 3);
    }
    alarm(5);
    union { struct _pulse pulse; uint32_t request; } msg{};
    uint32_t reply = 0;
    struct _msg_info info{};
    int id = MsgReceive(channel, &msg, sizeof msg, &info);
    if (id <= 0 || info.srcmsglen != sizeof(uint32_t) || msg.request != 0x54560001) return 4;
    reply = msg.request + 1;
    if (MsgReply(id, 0, &reply, sizeof reply) < 0) return 5;
    int status;
    if (waitpid(child, &status, 0) != child || !WIFEXITED(status) || WEXITSTATUS(status)) return 6;
    ChannelDestroy(channel);
    std::puts("TraceVault QNX IPC round trip verified");
}
