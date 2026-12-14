// Standalone SVG plate exporter. Inputs use a common 15360 x 8640 artboard.
// Build on Linux (runtime shared libraries suffice):
// g++ -O3 -std=c++17 scene/paint.cpp -o builds/painter -l:librsvg-2.so.2 -l:libcairo.so.2 -l:libwebp.so.7 -l:libgio-2.0.so.0 -l:libgobject-2.0.so.0 -l:libglib-2.0.so.0
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <sys/resource.h>
#include <unistd.h>

// Public C ABI. No private Cairo, librsvg or WebP structures are accessed.
extern "C" {
struct cairo_surface_t; struct cairo_t; struct RsvgHandle; struct GFile;
struct GError { unsigned domain; int code; char* message; };
struct RsvgRectangle { double x, y, width, height; };
void g_error_free(GError*); void g_object_unref(void*);
GFile* g_file_new_for_path(const char*);
RsvgHandle* rsvg_handle_new_from_gfile_sync(GFile*, int, void*, GError**);
int rsvg_handle_render_document(RsvgHandle*, cairo_t*, const RsvgRectangle*, GError**);
void rsvg_handle_set_dpi(RsvgHandle*, double);
cairo_surface_t* cairo_image_surface_create(int,int,int);
int cairo_surface_status(cairo_surface_t*);
const char* cairo_status_to_string(int);
void cairo_surface_destroy(cairo_surface_t*);
void cairo_surface_flush(cairo_surface_t*);
void cairo_surface_mark_dirty(cairo_surface_t*);
unsigned char* cairo_image_surface_get_data(cairo_surface_t*);
int cairo_image_surface_get_stride(cairo_surface_t*);
cairo_t* cairo_create(cairo_surface_t*);
void cairo_destroy(cairo_t*);
int cairo_status(cairo_t*);
void cairo_scale(cairo_t*,double,double);
void cairo_translate(cairo_t*,double,double);
void cairo_set_source_surface(cairo_t*,cairo_surface_t*,double,double);
void cairo_paint(cairo_t*);
int cairo_surface_write_to_png(cairo_surface_t*, const char*);
size_t WebPEncodeLosslessBGRA(const uint8_t*, int, int, int, uint8_t**);
size_t WebPEncodeBGRA(const uint8_t*, int, int, int, float, uint8_t**);
void WebPFree(void*);
}

// Advanced libwebp API (src/webp/encode.h, encoder ABI 2). The user's
// installed header takes precedence. A runtime-only Linux system uses the
// published ABI prefix followed by unused, aligned reserve for the rest.
#if __has_include(<webp/encode.h>)
#include <webp/encode.h>
#else
extern "C" {
struct alignas(16) WebPConfig { unsigned char reserved[512]; };
struct WebPPicture {
    int use_argb, colorspace, width, height;
    uint8_t* planes[3];
    int strides[2];
    uint8_t* alpha;
    int alpha_stride;
    uint32_t reserved1[2];
    uint32_t* argb;
    int argb_stride;
    uint32_t reserved2[3];
    int (*writer)(const uint8_t*,size_t,const WebPPicture*);
    void* custom_ptr;
    unsigned char reserved3[512];
};
int WebPConfigInitInternal(WebPConfig*,int,float,int);
int WebPPictureInitInternal(WebPPicture*,int);
int WebPConfigLosslessPreset(WebPConfig*,int);
int WebPValidateConfig(const WebPConfig*);
int WebPEncode(const WebPConfig*,WebPPicture*);
void WebPPictureFree(WebPPicture*);
}
static int WebPConfigInit(WebPConfig* c){return WebPConfigInitInternal(c,0,75.f,0x020f);}
static int WebPPictureInit(WebPPicture* p){return WebPPictureInitInternal(p,0x020f);}
#endif

using namespace std;
namespace fs=std::filesystem;
using Surface=unique_ptr<cairo_surface_t,decltype(&cairo_surface_destroy)>;
using Context=unique_ptr<cairo_t,decltype(&cairo_destroy)>;
using Clock=chrono::steady_clock;
constexpr RsvgRectangle board {0,0,15360,8640};
struct Options {
    fs::path list, layers, png, webp;
    int w=15360,h=8640, quality=-1, effort=-1;
    RsvgRectangle box=board;
    bool large=false;
};
static void usage(){
    cerr << "painter --list paths.txt --width 15360 [--layers DIR] [--png plate.png] [--webp plate.webp]\n"
         << "        [--viewbox X Y W H] [--effort 0..9 | --quality 0..100] [--large]\n"
         << "One SVG file per line, back to front, relative to working directory. Use - for stdin.\n"
         << "The common artboard is 15360x8640. Output height follows the crop. Layer filenames\n"
         << "use SVG stems. WebP is lossless unless --quality selects lossy RGB. Alpha stays lossless.\n"
         << "--effort controls lossless encoding: 0 for speed, 9 for smallest files.\n"
         << "--large relaxes XML limits for trusted locally generated plates only.\n";
}
static double num(const string& s){
    size_t n=0; double v=stod(s,&n);
    if(n!=s.size() || !isfinite(v)) throw runtime_error("invalid number "+s);
    return v;
}
static Options parse(int argc,char** argv){
    Options o;
    for(int i=1;i<argc;++i){
        string arg=argv[i];
        auto next=[&]()->string{ if(++i>=argc) throw runtime_error("missing value for "+arg); return argv[i]; };
        if(arg=="--list") o.list=next();
        else if(arg=="--width"){
            double v=num(next());
            if(v<1 || v>32767 || v!=floor(v)) throw runtime_error("width must be an integer from 1 to 32767");
            o.w=int(v);
        }
        else if(arg=="--viewbox"){
            o.box.x=num(next());o.box.y=num(next());o.box.width=num(next());o.box.height=num(next());
        }
        else if(arg=="--layers") o.layers=next();
        else if(arg=="--png") o.png=next();
        else if(arg=="--webp") o.webp=next();
        else if(arg=="--quality"){
            double v=num(next());
            if(v<0 || v>100 || v!=floor(v)) throw runtime_error("quality must be an integer from 0 to 100");
            o.quality=int(v);
        }
        else if(arg=="--effort"){
            double v=num(next());
            if(v<0 || v>9 || v!=floor(v)) throw runtime_error("effort must be an integer from 0 to 9");
            o.effort=int(v);
        }
        else if(arg=="--large") o.large=true;
        else if(arg=="--help" || arg=="-h"){usage();exit(0);}
        else throw runtime_error("unknown option: "+arg);
    }
    if(o.list.empty() || (o.layers.empty() && o.png.empty() && o.webp.empty())){
        usage(); throw runtime_error("supply an input list and one or more outputs");
    }
    if(o.quality>=0 && o.effort>=0) throw runtime_error("choose --quality or --effort");
    if(o.box.width<=0 || o.box.height<=0) throw runtime_error("invalid crop size");
    double h=round(o.w * o.box.height/o.box.width);
    if(!isfinite(h) || h<1 || h>32767) throw runtime_error("crop height out of range");
    o.h=int(h);
    if(max(o.w,o.h)>16383 && (!o.webp.empty() || !o.layers.empty()))
        throw runtime_error("max WebP dimension is 16383 pixels");
    return o;
}
struct Plate {fs::path svg,layer;};
static vector<Plate> inputs(const Options& o){
    ifstream f;
    if(o.list!="-"){f.open(o.list);if(!f) throw runtime_error("cannot open "+o.list.string());}
    istream& in=o.list=="-" ? cin : f;
    vector<Plate> plates; set<fs::path> names;
    auto norm=[](const fs::path& p){return fs::absolute(p).lexically_normal();};
    auto reserve=[&](const fs::path& p){
        if(!p.empty() && !names.insert(norm(p)).second) throw runtime_error("duplicate output path "+p.string());
    };
    reserve(o.png);reserve(o.webp);
    string line;
    while(getline(in,line)){
        if(line.compare(0,3,"\xEF\xBB\xBF")==0) line.erase(0,3);
        size_t start=line.find_first_not_of(" \t\r");
        if(start==string::npos || line[start]=='#')continue;
        line=line.substr(start,line.find_last_not_of(" \t\r")-start+1);
        Plate p{line,{}};
        if(!fs::is_regular_file(p.svg)) throw runtime_error("cannot read SVG "+line);
        if(!o.layers.empty()){p.layer=o.layers/(p.svg.stem().string()+".webp"); reserve(p.layer);}
        plates.push_back(p);
    }
    if(!in.eof())throw runtime_error("error reading list");
    if(plates.empty())throw runtime_error("empty input list");
    for(auto& p:plates) if(names.count(norm(p.svg))) throw runtime_error("output would overwrite input");
    if(o.list!="-" && names.count(norm(o.list))) throw runtime_error("output would overwrite list");
    for(auto& p:names)fs::create_directories(p.parent_path());
    return plates;
}
static void check(int status){if(status) throw runtime_error(cairo_status_to_string(status));}
static Surface image(const Options& o){
    Surface s(cairo_image_surface_create(0 /*CAIRO_FORMAT_ARGB32*/,o.w,o.h),cairo_surface_destroy);
    check(cairo_surface_status(s.get()));return s;
}
static void fail(GError* e, const fs::path& p){
    string msg=e ? e->message : "SVG operation failed";
    if(e)g_error_free(e);
    throw runtime_error(p.string()+": "+msg);
}
static void draw(const Options& o, const fs::path& p, Surface& s){
    GError* err=nullptr;
    unique_ptr<GFile,decltype(&g_object_unref)> f(g_file_new_for_path(p.c_str()),g_object_unref);
    unique_ptr<RsvgHandle,decltype(&g_object_unref)> doc(
        rsvg_handle_new_from_gfile_sync(f.get(),o.large ? 1 : 0,nullptr,&err),g_object_unref);
    if(!doc)fail(err,p);
    rsvg_handle_set_dpi(doc.get(),96);
    Context c(cairo_create(s.get()),cairo_destroy);
    double scale=o.w/o.box.width;
    cairo_scale(c.get(),scale,scale);
    cairo_translate(c.get(),-o.box.x,-o.box.y);
    if(!rsvg_handle_render_document(doc.get(),c.get(),&board,&err))fail(err,p);
    check(cairo_status(c.get()));check(cairo_surface_status(s.get()));
}
static void composite(Surface& total, Surface& layer){
    Context c(cairo_create(total.get()),cairo_destroy);
    cairo_set_source_surface(c.get(),layer.get(),0,0);
    cairo_paint(c.get());check(cairo_status(c.get()));
}
struct Temp {
    fs::path dest,tmp;
    explicit Temp(const fs::path& p):dest(p),tmp(p.string()+".tmp-"+to_string(getpid())){}
    void commit(){fs::rename(tmp,dest);tmp.clear();}
    ~Temp(){if(!tmp.empty()){error_code e;fs::remove(tmp,e);}}
};
static void png(Surface& s,const fs::path& dest){
    Temp t(dest);check(cairo_surface_write_to_png(s.get(),t.tmp.c_str()));t.commit();
}
static int sendBytes(const uint8_t* bytes, size_t len, const WebPPicture* p){
    return !len || fwrite(bytes,1,len,static_cast<FILE*>(p->custom_ptr))==len;
}
// The straight-alpha ARGB pixels stay in their original storage. This path
// avoids the full-sized pixel copy in WebPEncodeLosslessBGRA.
static void streamWebP(uint8_t* data,int stride,const fs::path& dest,const Options& o){
    WebPConfig config{};
    WebPPicture pic{};
    if(!WebPConfigInit(&config) || !WebPConfigLosslessPreset(&config,o.effort) ||
       !WebPValidateConfig(&config) || !WebPPictureInit(&pic))
        throw runtime_error("WebP encoder ABI or configuration error");
    Temp t(dest);
    FILE* file=fopen(t.tmp.c_str(),"wb");
    if(!file) throw runtime_error("cannot create "+t.tmp.string());
    pic.use_argb=1;pic.width=o.w;pic.height=o.h;
    pic.argb=reinterpret_cast<uint32_t*>(data);pic.argb_stride=stride/4;
    pic.writer=sendBytes;pic.custom_ptr=file;
    int ok=WebPEncode(&config,&pic);
    WebPPictureFree(&pic);
    if(fclose(file) || !ok)throw runtime_error("WebP encode/write failed: "+dest.string());
    t.commit();
}
// Final consumer: convert premultiplied Cairo ARGB in place after composition
// and after PNG export. Never feed these straight-alpha bytes back into Cairo.
static void webp(Surface& s,const fs::path& dest,const Options& o){
    cairo_surface_flush(s.get());check(cairo_surface_status(s.get()));
    auto* data=cairo_image_surface_get_data(s.get());
    int stride=cairo_image_surface_get_stride(s.get());
    for(int y=0;y<o.h;++y){
        auto* row=reinterpret_cast<uint32_t*>(data+size_t(y)*stride);
        for(int x=0;x<o.w;++x){
            uint32_t v=row[x],a=v>>24;
            if(a!=255 && a!=0){
                auto straight=[a](uint32_t c){return min(255u,((c&255u)*255u+a/2u)/a);};
                v=(a<<24)|(straight(v>>16)<<16)|(straight(v>>8)<<8)|straight(v);
            }
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
            if(o.effort<0)v=__builtin_bswap32(v);
#endif
            row[x]=v;
        }
    }
    if(o.effort>=0)return streamWebP(data,stride,dest,o);
    uint8_t* bytes=nullptr;
    size_t size=o.quality<0 ? WebPEncodeLosslessBGRA(data,o.w,o.h,stride,&bytes)
                            : WebPEncodeBGRA(data,o.w,o.h,stride,float(o.quality),&bytes);
    unique_ptr<uint8_t,decltype(&WebPFree)> buf(bytes,WebPFree);
    if(!size || !bytes) throw runtime_error("WebP encoding failed: "+dest.string());
    Temp t(dest); ofstream out;
    out.exceptions(ios::failbit|ios::badbit);
    out.open(t.tmp,ios::binary);out.write(reinterpret_cast<char*>(bytes),size);out.close();t.commit();
}
// Scales are expressed in the coordinate space of the drawing. Render an
// irregular wash inside each path, preserving alpha and all reference points.
static float wash(int x,int y) {
    uint32_t b = uint32_t(x)*0x731b9049u ^ uint32_t(y)*0x9e3779b1u;
    b ^= b >> 16; b *= 0x7feb352du; b ^= b >> 15; b *= 0x846ca68bu; b ^= b>>16;
    return (b & 65535u)*(1.f/32768)-1.f;
}
static float grain(float x, float y, float w, float h){
    x/=w;y/=h;
    int u=floor(x),v=floor(y);
    float a=x-u,b=y-v;a=a*a*(3-2*a);b=b*b*(3-2*b);
    return (wash(u,v)*(1-a)+wash(u+1,v)*a)*(1-b)+(wash(u,v+1)*(1-a)+wash(u+1,v+1)*a)*b;
}
static void brush(const Options& o,const fs::path& name, Surface& layer){
    auto key=name.stem().string();
    if(key=="light")return;
    bool earth=key=="earth",water=key=="water",ground=earth||key=="lots"||key=="roads",trees=key=="trees"||key=="groves";
    cairo_surface_t *s=layer.get();
    cairo_surface_flush(s);
    float dx=o.box.width/o.w, dy=o.box.height/o.h;
    auto buf=cairo_image_surface_get_data(s);
    int stride=cairo_image_surface_get_stride(s);
    for(int j=0;j<o.h;j++){
        auto row=reinterpret_cast<uint32_t*>(buf+size_t(j)*stride);
        float y=o.box.y+(j+.5f)*dy;
        for(int i=0;i<o.w;i++){
            uint32_t px=row[i];int a=px>>24;
            if(a<3)continue;
            float x=o.box.x+(i+.5f)*dx;
            float warm=x/15360-.5;
            float cloud=grain(x+312,y-51,660,395);
            float val=grain(x,y,153,117)*6+cloud*11+warm*6;
            if(ground) {
                val+=grain(x+864,y,32,24)*6+grain(x,y+712,9,6)*6+grain(x,y,3,2)*5;
                if(earth&&y<650)val*=.16+.8*y/650;
            }else if(water){
                val+=grain(x,y,80,11)*6+grain(x,y,16,2)*9+grain(x,y,7,1)*5;
                if(x>8800)val+=max(0.f,grain(x,y,12,2)-.42f)*36;
            }else val+=grain(x,y,7,5)*(trees?11:4);
            float f=a/255.f;
            float grainval=wash(int(x),int(y))*(ground?5.6f:4.5f);
            float d=(val+grainval)*f;
            auto tint=[&](int c,float gain,float ext){return std::clamp(int(c+d*gain+ext*f+.5f),0,a);};
            int r=tint(px>>16&255,1.10,3*warm),g=tint(px>>8&255,1.0,0),b=tint(px&255,.86,-4*warm);
            row[i]=(uint32_t(a)<<24)|(r<<16)|(g<<8)|b;
        }
    }
    cairo_surface_mark_dirty(s);
}

static double elapsed(Clock::time_point t){return chrono::duration<double>(Clock::now()-t).count();}
int main(int argc,char**argv)try{
    auto start=Clock::now();auto o=parse(argc,argv);auto plates=inputs(o);
    Surface total(nullptr,cairo_surface_destroy);
    if(!o.png.empty() || !o.webp.empty())total=image(o);
    cerr<<fixed;cerr.precision(2);
    cerr<<"Output "<<o.w<<"x"<<o.h<<" px, "<<plates.size()<<" SVGs\n";
    size_t i=0;
    for(const auto& p:plates){
        auto t=Clock::now();cerr<<"["<<++i<<"/"<<plates.size()<<"] "<<p.svg.string()<<flush;
        auto layer=image(o);draw(o,p.svg,layer);brush(o,p.svg,layer);
        if(total)composite(total,layer);
        cerr<<"  paint "<<elapsed(t)<<" s"<<flush;
        if(!p.layer.empty()){t=Clock::now();webp(layer,p.layer,o);cerr<<"  WebP "<<elapsed(t)<<" s";}
        cerr<<"\n";
    }
    if(!o.png.empty()){cerr<<"PNG  "<<o.png.string()<<"\n";png(total,o.png);}
    if(!o.webp.empty()){cerr<<"WebP "<<o.webp.string()<<"\n";webp(total,o.webp,o);}
    rusage ru{};getrusage(RUSAGE_SELF,&ru);
    cerr<<"Done in "<<elapsed(start)<<" s, peak RSS "<<ru.ru_maxrss/1024.<<" MiB\n";
    return 0;
}catch(const exception& e){cerr<<"\npainter: "<<e.what()<<"\n";return 1;}
