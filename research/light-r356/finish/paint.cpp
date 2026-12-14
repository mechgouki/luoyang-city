// R35.6.2 — compose the view on the original 15,360 x 8,640 grid.
// Inputs: see masks.sh and materials.sh.  Output: packed sRGB, no header.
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
        string path="render/"+name+(c==1?".mask":c==3?".rgb":".rgba");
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
Pic base("base",W,H,3),water("water"),houses("houses"),lots("lots"),groves("groves"),
trees("trees"),density("density"),leaf("leaf"),shore("shore"),bank("bank"),roads("roads"),
pathmask("path"),yards("yards"),buildings("buildings"),guess("guess");
Pic leaves("canopy",1536,1024,3);
Pic courtyard("palace",1448,1086,3),temple("temple",1254,1254,3),market("market",1536,1024,3),
ferry("bridge",1536,1024,3),homes("district",1536,1024,3),south("xuanyang",1831,859,3),
field("farm",1881,836,3),hills("hills",2172,724,3),pagoda("tower",332,350,4);

struct Region{Pic *pic; int x,y,w,h;};
// Alternative small patches, excluding recognizable landmarks and main arteries.
// A patch is used only as material: positions cannot be inferred from it.
vector<Region> residential={
    {&homes,276,0,1250,375},{&homes,275,490,1259,533},
    {&market,0,0,1530,380},{&market,0,477,401,530},{&market,943,488,582,530},
    {&south,4,5,781,849},{&south,1024,5,797,849},
    {&temple,263,36,710,442},{&temple,276,955,678,297},
    {&courtyard,0,250,402,605},{&homes,276,0,1250,375},{&homes,275,490,1259,533}
};
vector<Region> crops={{&field,358,183,1518,649}};
vector<Region> woods={{&leaves,12,8,1503,1002}};
vector<Region> river={{&ferry,38,420,447,287},{&ferry,815,399,522,281},
                      {&ferry,1164,496,370,430},{&ferry,44,435,285,346}};
struct Patch{
    const Pic* pic;
    float u,v,a,b,c,d,light,tint;
    C sample(float x,float y)const{
        C p=pic->at(u+a*x+b*y,v+d*y+c*x);
        return p*C{light+tint,light,light-.82f*tint};
    }
};
struct Quilt{
    int w,h,nx,seed;
    vector<Patch> p;
    Quilt(vector<Region> &lib,int ww,int hh,int k,float scale,float depth):w(ww),h(hh),nx(W/w+3),seed(k){
        for(int j=0;j<H/h+3;j++) for(int i=0;i<nx;i++){
            auto u=[&](int id){return hash2(i,j,k*13+id);};
            auto f=lib[size_t(u(1)*lib.size())];
            // Limit local distortion, keep light and visible facades facing the same way.
            float s=scale*(.9f+.23f*u(2))*(1+depth*(.5f-(j*h/float(H))));
            float a=min(s,(f.w-8)/(1.32f*w)),d=min(s*(.961f+.08f*u(3)),(f.h-8)/(1.35f*h));
            float b=a*(.065f*(u(4)-.5f)+.059f*(i*w/float(W)-.5f));
            float c=d*(.044f*(u(5)-.5f)+.023f*(.5f-i*w/float(W)));
            float U=(f.w-1.28f*w*a)*u(6)+f.x+.14f*w*a;
            float V=(f.h-1.32f*h*d)*u(7)+f.y+.16f*h*d;
            p.push_back({f.pic,U,V,a,b,c,d,1+.105f*(u(8)-.5f),.088f*(u(9)-.5f)});
        }
    }
    C sample(float x,float y,float wobbleA,float wobbleB)const{
        x+=.32f*w; y+=.57f*h;
        float fx=(x+wobbleA)/w,fy=(y+wobbleB)/h;
        int i=fx,j=fy;
        float s=step(.062f,0,fx-i),t=step(.078f,0,fy-j);
        int n=i+j*nx;
        x-=i*w;y-=j*h;
        C a=p[n].sample(x,y);
        if(s>0&&i>0)a=lerp(a,p[n-1].sample(x+w,y),s);
        if(t>0&&j>0){
            C b=p[n-nx].sample(x,y+h);
            if(s>0&&i>0)b=lerp(b,p[n-nx-1].sample(x+w,y+h),s);
            a=lerp(a,b,t);
        }
        return a;
    }
};
Quilt town(residential,262,176,15,1.10,.4),fields(crops,413,280,29,1,.45),
canopy(woods,361,231,12,1.27,.36),stream(river,229,185,45,.92,.05);
float windowF(float x,float y,float l,float t,float r,float b,float sx,float sy){
    return ease(min(min(x-l,r-x)/sx,min(y-t,b-y)/sy));
}
C tone(C v,float contrast,float sat,float lift){
    float y=v.l(); return (v-grey(y))*sat+grey((y-116)*contrast+116+lift);
}

// Registration offsets in source pixels. The displacement field decays
// smoothly outside each local set of controls. The upright tower is independent.
struct Tie{float x,y,u,v,reach;};
const vector<Tie> hall={
    {7703.16,2998.19,688,385,143},{7563.45,2999.94,557,385,105},{7841.84,3005.85,816,391,105},
    {7690.26,3395.92,676,743,96},{7687.63,3476.8,675,817,97},
    {7684.5,3573.33,667,906,116},{7625.98,3614.72,612,949,86},{7727.78,3619.54,714,953,88},
    {7470.2,2811.68,477,210,135},{8352.29,2810.52,1281,211,134}};
const vector<Tie> sanctuary={{7161.57,4340.22,494,779,134},{7178.34,4243.23,520,667,102},
    {7139.4,4468.41,473,896,115},{7012.28,4328.79,334,752,123},{7664.32,4311.36,1026,740,201}};
const vector<Tie> southern={{7628.56,5560.71,892,409,178}};
C registered(const Pic &p,float x,float y,float x0,float y0,float w,float h,const vector<Tie> &ties){
    float a=p.w/w,b=p.h/h,du=0,dv=0,s=1;
    for(auto z:ties){
        float dx=x-z.x,dy=y-z.y,F=(dx*dx+dy*dy)/(z.reach*z.reach);
        if(F<1){
            float t=(1-F)*(1-F)/(F+.000001f);
            du+=(z.u-(z.x-x0)*a)*t;dv+=(z.v-(z.y-y0)*b)*t;s+=t;
        }
    }
    float uu=(x-x0)*a+du/s,vv=(y-y0)*b+dv/s;
    if(&p==&courtyard&&vv>360&&vv<771){
        // Remove two thin vertical strokes inherited from the material sample.
        float row=uu<715?537.f:949.f;
        float off=uu-row;
        if(abs(off)<7){
            float edge=step(7,3.1f,abs(off));
            return lerp(p.at(uu,vv),p.at(uu+8.3f,vv),edge);
        }
    }
    return p.at(uu,vv);
}
C paint(float x,float y) {
    // All decisions refer to original pixels, never to the previous output.
    C raw=base.rgb(x,y);
    float n=wave(x,y,60,54,27),m=wave(x,y,19,16,185),l=wave(x,y,335,282,118);
    float region=wave(x,y,979,729,336);
    float g=hash2(x,y,201)*2-1;
    float edgex=11*n+5*m,edgey=wave(x,y,52,68,49)*10+wave(x,y,23,24,29)*4;
    float ar=roads.m(x,y),road=pathmask.m(x,y),wet=water.m(x,y);
    float rim=shore.m(x,y),riparian=bank.m(x,y);
    float blocks=density.m(x,y),leafage=leaf.m(x,y),gardens=yards.m(x,y);
    float tree=sat(groves.m(x,y)+trees.m(x,y)),roof=houses.m(x,y);
    float grass=lots.m(x,y);
    float core=windowF(x,y,6170,1390,10180,5690,350,750);
    float center=windowF(x,y,6750,1930,8650,4230,450,410);
    float urban=step(.007f,.072f,blocks+.029f*gardens+.006f*n);
    float farm=step(.05f,.6f,gardens);
    C orig=tone(raw,1.29,1.07,-27);
    C f=fields.sample(x,y,edgex,edgey);
    C land=lerp(f,orig,.14f+.12f*grass);
    float gardenBelt=windowF(x,y,7790,1430,9570,2950,348,325);
    C grove=tone(canopy.sample(x,y,edgex,edgey),.91f,.79f,6);
    grove=grove*C{1.043f,.984f,1.049f};
    float park=step(.11f,.35f,leafage+.049f*n+.022f*m)*(1-urban*.85f);
    float gallery=step(.025f,.42f,riparian)*step(.012f,.29f,leafage);
    park=max(park,gallery);
    if(park>0)land=lerp(land,grove,step(.07f,.64f,park)*.94f);
    // Historic housing density controls the transition to open villages.
    if(urban>0){
        C a=town.sample(x,y,edgex,edgey);
        float warm=step(.02f,.25f,blocks), orch=step(.03f,.24f,leafage);
        a=tone(a,1.035f,1.f- .035f*warm,-3+4*orch);
        a=a*C{1.013f+.04f*region,1.008f,1.048f-.05f*region};
        float old=.016f+.041f*roof+.017f*tree+.019f*core;
        land=lerp(land,lerp(a,orig,old),urban);
    }
    // Keep the original register legible in open court and garden spaces.
    if(center>0||core>0){
        float empty=(1-urban)*max(center,.91f*core);
        C soil=orig+grey(-12+10*m+8*n+6*g);
        C garden=lerp(soil,grove,step(.015f,.57f,park+gardenBelt*.19f));
        if(gardenBelt>.1f)garden=lerp(garden,grove,step(.09f,.22f,leafage+.063f*n+.05f*m));
        land=lerp(land,garden,empty*(1-step(.12f,.29f,rim)));
    }
    if(!farm&&tree>.2f&&park<.36f&&urban<.4f)
        land=lerp(land,grove,tree*.91f);
    // The visual breathing space between disconnected strokes remains earth or shrubbery.
    float outside=step(.019f,.20f,road)*(1-step(.16f,.44f,road));
    if(outside>0)land=lerp(land,grove,outside*step(.1f,.7f,n+.52f*m)*.71f);
    // Open streets, rammed earth wall tops and canal banks follow their masks.
    if(road>.015f||ar>.01f){
        float light=raw.l();
        float dust=6.1f*n+5.7f*m+9.2f*g;
        C street=tone(raw,1.16f,1.21f,-26)*C{1.035f,.99f,.95f};
        float drift=wave(x,y,3,14,33)+wave(x,y,17,3,12);
        street=street+grey(dust+3*drift);
        C margin=lerp(land,street,step(.075f,.52f,road)*.43f);
        if(light>165&&ar>.68f&&x>177&&x<W-177&&y>1480&&y<7350){
            float east=roads.m(x-78,y)*roads.m(x+78,y);
            float north=roads.m(x,y-78)*roads.m(x,y+78);
            if(east>.79f&&north<.22f&&roads.m(x,y+28)*roads.m(x,y-28)<.45f){
                // A narrow band of traffic from a horizontal street. Use the centre
                // of its local cross-section, not the local gradient as a coordinate.
                float up=0,down=0;
                for(int k=1;k<=52;k++){
                    if(roads.m(x,y-k)<.52f)break;
                    up+=1;
                }
                for(int k=1;k<=52;k++){
                    if(roads.m(x,y+k)<.52f)break;
                    down+=1;
                }
                float offset=.5f*(up-down);
                float u=10+fmodf(x+int(y/680)*193.f,360);
                C a=courtyard.at(u,210+1.10f*offset);
                float coverage=step(18,11,abs(offset))*step(30,43,up+down);
                street=lerp(street,a,coverage*.76f);
            }
        }
        float opaque=step(.24f,.95f,ar);
        // Dark pedestrians and wheels, where present in the source, keep their silhouettes.
        if(light<118)street=street+grey(-5);
        land=lerp(margin,street,opaque);
    }
    if(wet>.01f||rim>.015f){
        float river=step(.045f,.32f,riparian)*step(5400,5930,y);
        float pond=windowF(x,y,8720,2138,9410,2530,110,90);
        float twirl=wave(x+18*n,y+3*m,30,4,18);
        float open=step(.055f,.62f,rim);
        C channel=lerp(C{75,95,73},C{71,103,107},open);
        channel=channel+grey(5*n+3*m+7*twirl+4*g-9*(1-open)+7*l);
        if(river<.6f){
            // Do not let the road pigment shine through the pond. The original
            // conflicting candidates can still be read separately on the drawing.
            float shoulders=step(.021f,.18f,rim+.012f*n);
            float greenery=step(-.47f,.59f,n+1.21f*m+.75f*tree);
            C ledge=lerp(C{130,111,75}+grey(9*n+9*g),grove,greenery);
            land=lerp(land,ledge,shoulders*(1-step(.3f,.77f,ar))*.98f);
            if(pond>0){
                float w=step(.022f,.53f,rim);
                land=lerp(land,grove,w*(1-step(.21f,.93f,wet))*.87f);
                channel=lerp(channel,C{52,84,88}+grey(11*n+5*twirl+6*l),.43f*pond);
            }
        }
        if(river>.01f){
            C flow=stream.sample(x,y,edgex,edgey);
            // Keep high frequencies from the ripples. Rebuild the underlying
            // surface across the whole river without rectangular changes in tone.
            float low=(stream.sample(x+6,y+3,edgex,edgey).l()+stream.sample(x-6,y-3,edgex,edgey).l()
                      +stream.sample(x+2,y-4,edgex,edgey).l()+stream.sample(x-2,y+4,edgex,edgey).l())*.25f;
            float texture=(flow.l()-low)*.86f;
            float streak=wave(x+y*.84f,y-x*.052f+13*n+5*m,630,36,9);
            float drift=wave(x+y*.34f,y+48*wave(x,y,700,450,7)+2*m,220,15,16);
            float gleam=step(-.25f,1,streak)*step(-.4f,.95f,region);
            float shimmer=wave(x+11*n,y+2*m,9,2.5,31);
            float glint=step(.63f,1,shimmer)*step(-.52f,.82f,drift)*step(.2f,.86f,l);
            C waterbody=C{68,100,107}+grey(3*l+2*n+m+3*shimmer+6*gleam+5*streak+5*drift+texture+39*glint);
            C shoal=lerp(C{118,128,99}+grey(n*13+g*7+texture),waterbody,.44f);
            waterbody=lerp(shoal,waterbody,step(.5f,.98f,rim));
            // The thin boats and sandbars of the previous plate stay visible.
            float shoals=step(-3,27,raw.r-raw.b)*step(.985f,1.f,rim)*step(.72f,.9f,riparian);
            waterbody=lerp(waterbody,orig,shoals*.84f);
            channel=lerp(channel,waterbody,river);
            if(wet<.95f){
                C sand=C{167,142,104}+grey(13*g+8*m+14*n);
                float strip=step(.69f,.88f,rim+.044f*m+.069f*n);
                C coast=lerp(grove,sand,strip);
                land=lerp(land,coast,step(.025f,.23f,rim)*.98f);
            }
        }
        float occlusion=step(.28f,1,m+n+.28f*tree)*(1-step(.05f,.39f,rim));
        if(river>.9f){
            float coast=step(.53f,.75f,rim+.107f*m+.13f*n+.016f*g);
            C beach=lerp(grove,C{177,147,102}+grey(10*m+16*g+13*n),coast);
            land=lerp(land,beach,step(.015f,.31f,rim));
            float depth=step(.788f,.938f,rim+.045f*m+.010f*g+.024f*n);
            land=lerp(land,lerp(C{107,131,116}+grey(13*m+8*g),channel,step(.87f,.991f,rim)),depth);
        }else{
            land=lerp(land,channel,step(.08f,.79f,wet)*(1-.85f*occlusion));
        }
    }
    // Keep the two faded endpoints near the east gate. This is exposed
    // silt between masks; the road and water geometry is deliberately untouched.
    if(x>10020&&x<10260&&y>3500&&y<3780){
        float k=windowF(x+edgex,y+edgey,10027,3521,10254,3772,49,93);
        float edge=step(0,.9f,n+.77f*m)*step(12,61,abs(y-3659));
        C ochre=lerp(C{167,133,92}+grey(13*g+11*n+9*m),grove,edge);
        land=lerp(land,ochre,k*(1-step(.07f,.69f,ar))*(1-step(.07f,.92f,wet)));
    }
    float old=buildings.m(x,y);
    if(old>0)land=lerp(land,tone(raw,1.22,1.26,-12),step(.01f,.68f,old));
    // Aged autumn foliage, broken sun over the outer city.
    float cloud=wave(x+y*.4f,y,1570,570,120);
    float focus=windowF(x,y,4450,1110,10800,8070,2280,1840);
    float lighting=.983f+.079f*cloud+.068f*l+.066f*region+.029f*n+.035f*focus;
    lighting=lerp(lighting,1.004f+.048f*cloud+.033f*region,step(.3f,.96f,riparian));
    C v=land;
    float roadX=7664.32f-(y-4311.36f)*.026f;
    // Planting and traffic along the central avenue; never extend the drawn road mask.
    float dx=x-roadX;
    if(abs(dx)<126&&y>=3650&&y<7080){
        float width=53+36*step(6390,4750,y);
        float g=windowF(dx,y,-width-23,3670,width+23,7041,23,104);
        if(g>0){
            float t=fmodf((y-3650)*.815f,1130.f);
            C dust=temple.at(1027+dx*75.f/width,t+62);
            float cross=step(.04f,.4f,roads.m(roadX+135,y))*step(.04f,.4f,roads.m(roadX-135,y));
            float onroad=step(.16f,.75f,road+.12f*ar);
            v=lerp(v,dust,g*(1-cross*.92f)*onroad);
        }
    }
    if(x>3500&&x<5180&&y>4510&&y<5630){
        float k=windowF(x+edgex,y+edgey,3548,4562,5140,5608,185,154);
        // De-rotate the reference market square to the west-east road line.
        float u=(x-3500)*1536/1680;
        float t=(y-4510-(x-4340)*.025f)*1024/1120;
        v=lerp(v,market.at(u,t),k*(1-.75f*step(.12f,.83f,ar)));
    }
    if(x>6630&&x<8678&&y>5100&&y<6060){
        float k=windowF(x+edgex,y+edgey,6717,5165,8603,6044,215,144);
        C a=registered(south,x,y,6630,5100,2048,960,southern);
        v=lerp(v,a,k*(1-.94f*step(.32f,.85f,ar)*step(133,238,abs(dx))));
    }

    if(x>6690&&x<7878&&y>3610&&y<4798){
        float k=windowF(x+edgex*.45f,y,6700,3650,7873,4780,120,117);
        C a=registered(temple,x,y,6690,3610,1188,1188,sanctuary);
        v=lerp(v,a,k);
    }
    if(x>6950&&x<8534&&y>2580&&y<3768){
        float k=windowF(x+edgex*.34f,y,6955,2587,8531,3752,121,87);
        C a=registered(courtyard,x,y,6950,2580,1584,1188,hall);
        a=tone(a,.955f,.90f,-8)*C{.986f,.999f,1.044f};
        v=lerp(v,a,k);
    }
    if(x>=6890&&x<7222&&y>=4040&&y<4390){
        int i=x-6890,j=y-4040;
        float alpha=pagoda.pixels[4*(j*332+i)+3]*(1.f/255);
        C paint=pagoda.rgb(i,j);
        paint=tone(paint,1.14,1.06,-6)+grey(6*g+3*m);
        if(alpha<.8f&&x<7130)alpha=min(1.f,alpha*1.27f);
        v=lerp(v,paint,alpha);
    }
    if(y>5950&&x<10240&&rim>.99f&&riparian>.91f){
        // Small boats with wakes, illustrative only. Water checks avoid clipping a bank.
        int i=int(x/508),j=int(y/403);
        float px=508*i+113+hash2(i,j,12)*260,py=403*j+76+hash2(i,j,1)*252;
        float scale=.67f+.57f*hash2(i,j,32),sign=hash2(i,j,76)>.53f?1.f:-1.f;
        float bx=(x-px)*sign/scale;
        float by=(y-py)/scale+bx*.32f*(hash2(i,j,5)-.5f);
        if(abs(bx)<95&&abs(by)<23&&hash2(i,j,81)>.19f&&bank.m(px,py)>.986f){
            C hull=ferry.at(578+bx,632+by);
            float hullMask=windowF(bx,by,-27,-11,24,10,6,4);
            float wake=step(-12,-23,bx)*step(-94,-56,bx)*step(2.4f,.22f,abs(abs(by-3.f)+.112f*bx-1.2f*m));
            v=lerp(v,hull,hullMask)+grey(wake*(26+13*g));
        }
    }
    if(x>=6712&&x<8488&&y>=6690&&y<7874){
        float k=windowF(x+edgex*.52f,y+edgey*.52f,6721,6710,8480,7850,291,118);
        float f=(y-7051.812f)/459.918f;
        float center=7607.056f-6.24f*f;
        float offset=x-center;
        float u=773.f+offset*.867f-7*f;
        // Sample the banks independently from the row of hulls, leaving shallow water
        // visible at the ends. Do not extend the span to meet either bank.
        float t=322+f*382.f;
        float a=abs(offset);
        C photo=ferry.at(u,t);
        if(a<46&&y>7001&&y<7552){
            float side=step(-22,22,offset);
            float spread=36+9*step(0,42,a);
            C edge=lerp(ferry.at(773-7*f-spread,t),ferry.at(773-7*f+spread,t),side);
            float erase=step(46,24,a)*step(7001,7027,y)*step(7552,7527,y);
            photo=lerp(photo,edge,erase);
            if(y>=7052&&y<=7512){
                C bridge=ferry.at(u,310+f*403.f);
                photo=lerp(photo,bridge,step(35,22,a));
            }
        }
        v=lerp(v,photo,k);
    }
    // Soft, cool distance and broken patches of sunlight. No change to plan geometry.
    float altitude=step(5630,120,y);
    float veil=.023f+.291f*altitude*altitude+.009f*n+.013f*l+.015f*region;
    veil+=.033f*step(2800,550,y)*step(-1,.63f,cloud);
    float vignette=(x/W-.51f)*(x/W-.51f)*.33f+(y/H-.43f)*(y/H-.43f)*.15f;
    float eastern=step(9900,15500,x);
    C palette={.998f+.032f*eastern,1.008f,1.057f+.039f*altitude};
    v=tone(v,1.041f,.965f,-2);
    v=v*palette*(lighting-vignette)+C{3,3,5};
    v=lerp(v,C{156,184,203}+C{33,24,5}*eastern,veil);
    // Low, layered northern hills. Introduce detail from a second, finer scale
    // of terrain while retaining the broad skyline and asymmetry.
    if(y<1460){
        float a=(x/W)*2168, b=48+y*.489f+13*region+7*l+3*wave(x,y,175,260,14);
        C landscape=hills.at(a,b);
        float u=x*.343f;
        u=2170-abs(fmodf(u+1400,4340)-2170);
        float t=b*.96f+61*wave(x,1,2033,1,282);
        C ridge=hills.at(u,t);
        C blur=(hills.at(u-4,t)+hills.at(u+4,t)+hills.at(u,t+3)+hills.at(u,t-3))*.25f;
        float detail=step(30,295,y);
        landscape=lerp(landscape,ridge,.45f*detail)+(ridge-blur)*(.74f*detail)+grey((2*g+2*m+3*l)*detail);
        if(y>410)landscape=lerp(landscape,grove,step(410,1080,y)*.71f);
        landscape=lerp(landscape,C{165,183,195},step(344,1014,y)*.28f);
        float above=step(1260,740,y+region*184+l*128+n*35+95*urban);
        v=lerp(v,landscape,above);
    }
    return v;
}
int main(){
    vector<byte8> all(W*H*3);
    #pragma omp parallel for schedule(dynamic,16)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        C c=paint(x,y); auto p=all.data()+3*(y*W+x);
        p[0]=pack(c.r);p[1]=pack(c.g);p[2]=pack(c.b);
    }
    return fwrite(all.data(),1,all.size(),stdout)!=all.size();
}
