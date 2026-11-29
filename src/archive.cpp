// Target archive v1, for little-endian IEEE-754 QNX and host systems.
// Each checksum covers its record type and complete body. A truncated stream
// yields its verified prefix and a nonzero inspect status.
#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <deque>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>

namespace {
static_assert(std::endian::native == std::endian::little);
static_assert(sizeof(double)==8 && sizeof(float)==4 && std::numeric_limits<double>::is_iec559);
constexpr uint8_t header=1, raw=2, reduced=3, finish=4;
constexpr size_t overhead=5, header_bytes=72, footer_bytes=24;
struct Bytes {
    std::array<unsigned char,80> data{};
    size_t size=0;
    template<class T> void put(T value) {
        if (size+sizeof(T)>data.size()) throw std::runtime_error("record too large");
        std::memcpy(data.data()+size,&value,sizeof(T)); size+=sizeof(T);
    }
    template<class T> T get(size_t offset) const {
        if(offset+sizeof(T)>size) throw std::runtime_error("incomplete record");
        T value; std::memcpy(&value,data.data()+offset,sizeof(T));return value;
    }
};
uint32_t checksum(uint8_t kind,const Bytes& b) {
    uint32_t crc=0xffffffffu;
    auto feed=[&](uint8_t byte){
        crc^=byte;
        for(int i=0;i<8;++i) crc=(crc>>1)^((0u-(crc&1u))&0xedb88320u);
    };
    feed(kind);
    for(size_t i=0;i<b.size;++i) feed(b.data[i]);
    return ~crc;
}
void write_record(FILE* f,uint8_t kind,const Bytes& b) {
    uint32_t crc=checksum(kind,b);
    if(std::fputc(kind,f)==EOF || std::fwrite(b.data.data(),1,b.size,f)!=b.size ||
       std::fwrite(&crc,1,4,f)!=4) throw std::runtime_error("archive write failed");
}
struct Event {
    uint64_t id, time, latency;
    double x,y,p,pc;
    bool trigger,protect;
};
struct Model {
    double mx,my,sx,sy,sign,limit,latency;
};
double number(const char* s) {
    char* end;
    double d=std::strtod(s,&end);
    if(end==s||*end||!std::isfinite(d)) throw std::runtime_error("invalid numeric argument");
    return d;
}
uint64_t integer(const char* s) {
    uint64_t n;const char* end=s+std::strlen(s);
    auto result=std::from_chars(s,end,n);
    if(result.ec!=std::errc() || result.ptr!=end) throw std::runtime_error("invalid unsigned integer");
    return n;
}
void capture(FILE* f,uint64_t budget,uint64_t count,const Model& m,const std::string& policy, uint64_t routine_percent) {
    uint64_t bytes=header_bytes+footer_bytes+2*overhead;
    const uint64_t routine_limit = budget / 100 * routine_percent + budget % 100 * routine_percent / 100;
    uint64_t routine=0,seen=0,kept=0,next=0,last_time=0,post_until=0;
    bool incident=false;
    Bytes h; h.put(budget);h.put(count);
    for(double d:{m.mx,m.my,m.sx,m.sy,m.sign,m.limit,m.latency}) h.put(d);
    std::string line;
    if(!std::getline(std::cin,line)||line!="id,time_ns,latency_ns,x,y,probability")
        throw std::runtime_error("unsupported CSV schema");
    write_record(f,header,h);
    std::deque<Event> pending;
    auto save=[&](const Event& e){
        bool keep_raw=e.protect || policy=="raw";
        if(!keep_raw && policy!="adaptive") return;
        Bytes b;b.put(e.id);b.put(e.time);b.put(static_cast<uint8_t>(e.trigger));
        if(keep_raw){b.put(e.latency);b.put(e.x);b.put(e.y);b.put(e.p);}
        else b.put(static_cast<float>(e.pc));
        size_t cost=b.size+overhead;
        if(cost>budget-bytes || (!keep_raw && cost>routine_limit-routine)) return;
        write_record(f,keep_raw?raw:reduced,b);
        bytes+=cost;
        if(!keep_raw) routine+=cost;
        ++kept;
    };
    while(std::getline(std::cin,line)){
        if(std::count(line.begin(),line.end(),',')!=5) throw std::runtime_error("malformed observation");
        std::replace(line.begin(),line.end(),',',' ');
        std::istringstream row(line);Event e{};int64_t id,t,lat;
        if(!(row>>id>>t>>lat>>e.x>>e.y>>e.p)||!(row>>std::ws).eof()||
           id<0||t<0||lat<0||!std::isfinite(e.x)||!std::isfinite(e.y)||
           !std::isfinite(e.p)||e.p<0||e.p>1) throw std::runtime_error("invalid observation");
        e.id=id;e.time=t;e.latency=lat;
        if(e.id<next||e.id>=count||e.time<last_time) throw std::runtime_error("event outside expected stream");
        next=e.id+1;last_time=e.time;++seen;
        double a=(e.x-m.mx)/m.sx,b=(e.y-m.my)/m.sy*m.sign;
        e.pc=(a+b)/std::sqrt(2.);
        if(!std::isfinite(static_cast<float>(e.pc))) throw std::runtime_error("unrepresentable coefficient");
        e.trigger=e.latency>m.latency || (policy!="ring" && (a-b)*(a-b)/2>m.limit);
        if(e.trigger){
            incident=true;post_until=e.id+3;
            for(auto& old:pending) old.protect|=e.id-old.id<=3;
        }
        e.protect=incident && e.id<=post_until;
        pending.push_back(e);
        if(pending.size()>3){save(pending.front());pending.pop_front();}
    }
    if(std::cin.bad()) throw std::runtime_error("stream read failed");
    for(const auto& e:pending) save(e);
    Bytes tail;tail.put(seen);tail.put(kept);tail.put(bytes);
    write_record(f,finish,tail);
}
void inspect(FILE* f){
    uint64_t count=0,budget=0,bytes=0,kept=0,next=0;Model m{};
    std::puts("id,time_ns,trigger,tier,latency_ns,x,y,probability");
    for(;;){
        int kind=std::fgetc(f);
        if(kind==EOF) throw std::runtime_error("missing footer; verified prefix only");
        Bytes b;
        switch(kind){
        case header:b.size=header_bytes;break;
        case raw:b.size=49;break;
        case reduced:b.size=21;break;
        case finish:b.size=footer_bytes;break;
        default:throw std::runtime_error("unknown record");
        }
        uint32_t crc;
        if(std::fread(b.data.data(),1,b.size,f)!=b.size||std::fread(&crc,1,4,f)!=4||checksum(kind,b)!=crc)
            throw std::runtime_error("truncated or corrupt record");
        if((kind==header)!=(bytes==0)) throw std::runtime_error("invalid header position");
        bytes+=b.size+overhead;
        if(kind==header){
            budget=b.get<uint64_t>(0);count=b.get<uint64_t>(8);
            m={b.get<double>(16),b.get<double>(24),b.get<double>(32),b.get<double>(40),
               b.get<double>(48),b.get<double>(56),b.get<double>(64)};
        }else if(kind==finish){
            auto seen=b.get<uint64_t>(0);
            if(b.get<uint64_t>(8)!=kept||b.get<uint64_t>(16)!=bytes||bytes>budget||seen>count||kept>seen||
               std::fgetc(f)!=EOF||std::ferror(f)) throw std::runtime_error("invalid footer");
            std::cerr<<"source_missing="<<count-seen<<" policy_discarded="<<seen-kept<<" bytes="<<bytes<<"\n";
            return;
        }else{
            auto id=b.get<uint64_t>(0),t=b.get<uint64_t>(8);int trigger=b.get<uint8_t>(16);
            if(id<next||id>=count||bytes>budget) throw std::runtime_error("invalid record order or budget");
            next=id+1;++kept;
            std::cout<<id<<','<<t<<','<<trigger;
            if(kind==raw)std::cout<<",raw,"<<b.get<uint64_t>(17)<<','<<b.get<double>(25)<<','<<b.get<double>(33)<<','<<b.get<double>(41)<<'\n';
            else{
                double z=b.get<float>(17)/std::sqrt(2.);
                std::cout<<",pc1,,"<<m.mx+m.sx*z<<','<<m.my+m.sy*m.sign*z<<",\n";
            }
        }
    }
}
} // namespace
int main(int argc,char** argv){
    try{
        std::cout.precision(17);
        if(argc==3 && std::string(argv[1])=="inspect"){
            FILE* f=std::fopen(argv[2],"rb");if(!f)throw std::runtime_error("cannot open archive");
            inspect(f);std::fclose(f);return 0;
        }
        if((argc!=13 && argc!=14) || std::string(argv[1])!="capture")throw std::runtime_error("usage: archive inspect FILE | archive capture FILE BUDGET COUNT adaptive|raw|ring|combined-ring MX MY SX SY SIGN SPE LATENCY_NS [ROUTINE_PERCENT]");
        auto budget=integer(argv[3]),count=integer(argv[4]);std::string policy=argv[5];
        auto routine_percent = argc == 14 ? integer(argv[13]) : 50;
        Model m{number(argv[6]),number(argv[7]),number(argv[8]),number(argv[9]),number(argv[10]),number(argv[11]),number(argv[12])};
        if(budget<header_bytes+footer_bytes+2*overhead || !count || routine_percent > 100 || m.sx<=0||m.sy<=0||std::abs(m.sign)!=1||
           m.limit<0||m.latency<0||(policy!="adaptive" && policy!="raw" && policy!="ring" && policy!="combined-ring"))
            throw std::runtime_error("invalid configuration");
        FILE* f=std::fopen(argv[2],"wbx");if(!f)throw std::runtime_error("output must be a new writable file");
        capture(f,budget,count,m,policy,routine_percent);
        if(std::fclose(f)) throw std::runtime_error("flush failed");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
