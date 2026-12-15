// R36.2. RGB helpers from R35.6, in the R35.6 16K image frame.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using byte8=unsigned char;
constexpr int W=15360,H=8640;
struct C {
    float r,g,b;
    C operator+(C a)const{return {r+a.r,g+a.g,b+a.b};}
    C operator-(C a)const{return {r-a.r,g-a.g,b-a.b};}
    C operator*(float a)const{return {r*a,g*a,b*a};}
    C operator*(C a)const{return {r*a.r,g*a.g,b*a.b};}
    float l()const{return .26f*r+.62f*g+.12f*b;}
};
C grey(float l){return {l,l,l};}
float sat(float x){return clamp(x,0.f,1.f);}
float ease(float x){x=sat(x);return x*x*(3-2*x);}
float step(float a,float b,float x){return ease((x-a)/(b-a));}
template<class T>T lerp(T a,T b,float k){return a+(b-a)*k;}
float hash2(int x,int y,unsigned key=0){
    uint32_t n=(uint32_t)x*0xa511e9b3u+(uint32_t)y*0x63d83595u+key*0x9e3779b9u;
    n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;
    return (n>>8)*(1.f/16777216);
}
float noise(float x,float y,unsigned k=0){
    int i=floorf(x),j=floorf(y);float a=ease(x-i),b=ease(y-j);
    return lerp(lerp(hash2(i,j,k),hash2(i+1,j,k),a),
                lerp(hash2(i,j+1,k),hash2(i+1,j+1,k),a),b);
}
float wave(float x,float y,float w,float h,int key=0){return 2*noise(x/w,y/h,key)-1;}
byte8 pack(float x){return byte8(clamp(x+.5f,0.f,255.f));}
struct Pic {
    int w,h,n; vector<byte8> pixels;
    Pic(string name,int width=3840,int height=2160,int c=1):w(width),h(height),n(c),pixels(w*h*n){
        string path="work/"+name+(c==1?".mask":c==3?".rgb":".raw");
        auto fp=fopen(path.c_str(),"rb");
        if(!fp||fread(pixels.data(),1,pixels.size(),fp)!=pixels.size()||fgetc(fp)!=EOF)
            throw runtime_error(path);
        fclose(fp);
    }
    C rgb(int x,int y)const{
        auto p=pixels.data()+n*(y*w+x);return {float(p[0]),float(p[1]),float(p[2])};
    }
    C at(float x,float y)const{
        x=clamp(x,0.f,w-1.01f); y=clamp(y,0.f,h-1.01f);
        int i=x,j=y;
        return lerp(lerp(rgb(i,j),rgb(i+1,j),x-i),lerp(rgb(i,j+1),rgb(i+1,j+1),x-i),y-j);
    }
    float s(int x,int y)const{return pixels[y*w+x]*(1.f/255);}
    float m(float x,float y)const{
        x=clamp((x-1.5f)*.25f,0.f,w-1.01f);y=clamp((y-1.5f)*.25f,0.f,h-1.01f);
        int i=x,j=y;return lerp(lerp(s(i,j),s(i+1,j),x-i),lerp(s(i,j+1),s(i+1,j+1),x-i),y-j);
    }
};

struct Tie{float x,y,u,v,reach;};
struct Plate{
    Pic p;
    float x0,y0,w,h;
    vector<Tie> ties;
    Plate(string name,int wi,int hi,float ox,float oy,float dx,float dy,vector<Tie> t={}):
        p(name,wi,hi,3),x0(ox),y0(oy),w(dx),h(dy),ties(t){}
    C read(float x,float y)const{
        float a=p.w/w,b=p.h/h,du=0,dv=0,s=1;
        for(auto z:ties){
            float dx=x-z.x,dy=y-z.y,F=(dx*dx+dy*dy)/(z.reach*z.reach);
            if(F<1){
                float t=(1-F)*(1-F)/(F+.00001f);
                du+=(z.u-(z.x-x0)*a)*t;dv+=(z.v-(z.y-y0)*b)*t;s+=t;
            }
        }
        return p.at((x-x0)*a+du/s-.5f,(y-y0)*b+dv/s-.5f);
    }
};
Pic base("core",1650,2200,3),mask("tower",2656,2800,4),tower("tower",757,2078,3),
    oldroad("priorlink",756,2570,3);
Plate north("north",1792,877,7220,2030,1390,680,{{7475,2594,333,727,181},{8356,2589,1458,721,193}}),
    court("court",1484,1060,7290,2560,1190,850,{
    {7470.20,2811.68,214,311,190},{8352.29,2810.52,1326,311,198},
    {7703.16,2998.19,516,545,210},{7563.45,2999.94,342,548,112},{7841.84,3005.85,688,556,149},
    {7690.26,3395.92,506,1039,172},{7450,3300,198,923,156},{7860,3300,713,921,145}}),
    hall("hall",1448,1086,7410,2750,640,480,{
    {7703.16,2998.19,665,560,189},{7563.45,2999.94,346,558,133},{7841.84,3005.85,982,567,135},
    {7537,2908,276,358,122},{7873,2916,1047,370,131},{7530,3170,263,922,174},{7863,3170,1027,922,151}}),
    south("south",1893,831,7250,3210,1230,540,{
    {7690.26,3395.92,676,277,188},{7687.63,3476.8,670,402,149},{7684.5,3573.33,669,546,134},
    {7625.98,3614.72,586,624,112},{7727.78,3619.54,761,628,100},{7453,3300,311,137,160},
    {7860,3300,945,141,145},{7443,3580,296,569,163},{8321,3580,1661,563,148}}),
    gate("gate",1536,1024,7400,3290,570,380,{
    {7690.26,3395.92,785,288,124},{7687.63,3476.8,776,506,124},{7684.5,3573.33,769,768,109},
    {7625.98,3614.72,614,862,96},{7727.78,3619.54,885,875,110},
    {7519,3335,318,121,100},{7858,3335,1240,116,100},{7512,3568,312,753,110},{7851,3568,1227,755,113}}),
    west("west",916,1718,6830,2440,650,1220),
    road("road",1619,971,6830,3650,1650,990,{{7664.32,4311.36,826,650,260},
    {7681,3660,845,10,214},{7161.57,4340.22,324,675,172},{7139.4,4468.41,311,807,160}}),
    temple("temple",1254,1254,6850,3970,590,590,{
    {7161.57,4340.22,663,782,128},{7178.34,4243.23,694,592,135},
    {7139.40,4468.41,618,1063,142},{7012.28,4328.79,339,768,120}}),
    link("link",724,2172,7260-48.40f,4510,852.80,2570,{{7628.56,5560.71,354,888,220},
    {7644,5078,370,478,231},{7607.1,6990,341,2097,170}});
float rect(float x,float y,float a,float b,float c,float d,float right,float down){
    return step(0,right,min(x-a,c-x))*step(0,down,min(y-b,d-y));
}
C grade(C v,float saturation,float temp){
    return lerp(grey(v.l()),v,saturation)+C{1,0,-1.55f}*temp;
}
// Silhouette follows the nine visible eaves. Use the registered cast shadow from
// the R35.6 vector drawing, never its old colours for the timber or the tiles.
C upper(C v,float x,float y){
    if(x<6890||x>=7222||y<4040||y>=4390)return v;
    int i=(x-6890)*8,j=(y-4040)*8;
    float a=mask.pixels[4*(j*2656+i)+3]*(1.f/255);
    float u=(x-7094.5f)*5.93714f,b=(y-4040)*5.93714f;
    // The front roof lines are the registration controls, the finial is separate.
    static const float fy[]={4040,4069,4129.80,4153.69,4172.38,4192.90,4215.26,4239.48,4265.87,4294.96,4326.80,4359,4390};
    static const float ty[]={0,171,534,678,790,914,1048,1196,1353,1528,1718,1909,2096};
    for(int k=1;k<=12;k++)if(y<=fy[k]){
        b=lerp(ty[k-1],ty[k],(y-fy[k-1])/(fy[k]-fy[k-1]));break;
    }
    if(y>4145&&x<7137){
        v=v*(1.f-.75f*a*step(7137,7127,x));
    }
    if(u<141||u>638||b<150||b>2010)return v;
    C c=tower.at(u,b)*.32f+(tower.at(u-.74f,b-.74f)+tower.at(u+.74f,b-.74f)+tower.at(u+.74f,b+.74f)+tower.at(u-.74f,b+.74f))*.17f;
    float d=sqrtf(powf(c.r-178,2)+powf(c.g-150,2)+powf(c.b-120,2));
    float alpha=step(12,32,d);
    if(b>1580){
        // Remove the photographic backing shadow at the foot of the pagoda.
        float edge=lerp(233.f,203.f,(b-1720)/190.f);
        if(b>1650&&b<1735)edge=min(edge,205.f+max(0.f,1696-b)*.7f);
        if(b>1910+(u-203)*.073f)edge=340;
        if(b>1910+(u-203)*.073f&&u>408)alpha=0;
        alpha*=step(edge-3,edge+2,u);
    }
    c=grade(c,.91f,-2.9f)*.91f+C{14,11,8};
    return lerp(v,c,alpha);
}
C pix(float x,float y){
    C v=grade(base.at(x-6830-.5f,y-2440-.5f),1.09f,5.f);
    float nx=wave(x,y,19,20,11)*6+wave(x,y,5,6,9)*2;
    float ny=wave(x,y,31,20,18)*7+wave(x,y,6,6,12)*3;
    auto layer=[&](const Plate &s,float weight,float sat=1,float temp=0){
        if(weight>.001f)v=lerp(v,grade(s.read(x,y),sat,temp),weight);
    };
    layer(west,step(7477,7430,x+nx)*step(3660,3618,y+ny),.93f,-2);
    layer(north,step(7368,7417,x+nx)*step(2710,2665,y),.89f,-1.6f);
    layer(court,step(7399,7435,x+nx)*step(2593,2617,y+ny)*step(3410,3367,y),1,0);
    // Keep the three principal roofs and their two rows of porticoes in one exposure.
    layer(hall,rect(x,y+ny*.3f,7489,2859,7908,3210,24,23),1.014f,0);
    layer(south,step(7390,7420,x+nx)*step(3221,3272,y+ny*.47f)*step(3750,3715,y+ny),1,0);
    // Gate, twin platforms and guardhouses share a crop. Use the wider plate for
    // the long line of the rammed-earth front wall and the transversal street.
    float f=rect(x,y,7486,3304,7890,3580,18,23);
    float g=rect(x,y,7593,3467,7761,3649,9,5);
    float weight=max(f,g);
    if(weight>0){
        // Use a softer threshold where early autumn grass gives way to the
        // compacted surface in the large court, but do not blur the corridors.
        if(y<3350&&x>7538&&x<7833){
            float k=step(0,36,min(x-7538,7833-x));
            weight=lerp(weight,step(3305,3350,y+ny*2),k);
        }
        layer(gate,weight,1,0);
    }
    float begin=3666+ny*.72f;
    // Carry a continuous swathe of tread marks up to the gate. A short seam
    // south of the two parties of people avoids slicing through their shadows.
    float left=step(56,27,abs(x-7680));
    float join=lerp(begin,3696+ny*.38f,left);
    layer(road,step(max(3651.f,join-6),join+6,y),.90f,-1.8f);
    // Temple perimeter, outside lanes and worship hall precede tower painting.
    float xx=x+.125f*(y-4325),yy=y-(x-7161)*.069f;
    f=rect(xx+nx*.54f,yy+ny*.53f,6932,4088,7386,4530,27,30);
    layer(temple,f,.92f,-2.3f);
    // A faint diagonal on the dirt is severed from its owner in both sources.
    if(x>7648&&x<7668&&y>3643&&y<3660){
        float r=(y-3651.f)-(x-7658.f)*.61f;
        float t=rect(x,r,7649,-3.4f,7667,3.4f,5,2.f);
        v=lerp(v,south.read(x+11,y+12),t);
    }
    v=upper(v,x,y);
    return v;
}
C street(float x,float y){
    // The bank and northern gap at Yongqiao remain the original, including the
    // last rows. The new painting carries no new road or river geometry.
    C v=grade(oldroad.at(x-7260-.5f,y-4510-.5f),1.04f,4);
    float k=step(7006,6952,y+wave(x,y,28,19,20)*10);
    k*=step(0,9,min(x-7260,8016-x));
    C roadbed=link.read(x,y);
    if(y>6424&&y<6430&&x>7565&&x<7650){
        float alpha=rect(x,y,7565,6424.5f,7650,6429.9f,4,1.8f);
        alpha*=step(3,6,abs(x-7601.f))*step(1.6f,3.6f,abs(x-7629.5f));
        C earth=(link.read(x,y-3.4f)+link.read(x,y+3.4f))*.5f;
        roadbed=lerp(roadbed,earth+grey(9*(hash2(int(x),int(y),431)-.5f)),alpha*.86f);
    }
    return lerp(v,grade(roadbed,.92f,-1.7f),k);
}
int main(int argc,char**argv){
    bool isLink=argc>1&&string(argv[1])=="street";
    int w=isLink?756:3960,h=isLink?2570:5280;
    float scale=isLink?1:2.4f;
    vector<byte8> out(w*h*3);
    #pragma omp parallel for schedule(dynamic,16)
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        float x=(isLink?7260:6830)+(i+.5f)/scale;
        float y=(isLink?4510:2440)+(j+.5f)/scale;
        C p=isLink?street(x,y):pix(x,y);
        // A light atmospheric veil north of the palace, warmer reflected light to the south.
        float air=isLink?0.f:step(3890,2410,y)*.087f;
        p=lerp(grade(p,.946f,-.8f),C{170,182,196},air);
        p=p+grey(4.8f*(hash2(i,j,639)-.5f));
        auto a=&out[3*(i+j*w)];a[0]=pack(p.r);a[1]=pack(p.g);a[2]=pack(p.b);
    }
    return fwrite(out.data(),1,out.size(),stdout)==out.size()?0:1;
}
