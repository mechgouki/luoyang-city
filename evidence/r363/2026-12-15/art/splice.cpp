// Join the generated plates in the original pixel frame. Preserve original JPEG
// coefficients everywhere except 16-pixel coding units strictly inside a study.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstring>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <jpeglib.h>
using namespace std;
using U=unsigned char;
const int W=15360,H=8640;
static vector<U> original(3*W*H);
static jpeg_error_mgr err;
float ramp(float a,float b,float v) {float t=clamp((v-a)/(b-a),0.f,1.f);return t*t*(3-2*t);}
struct JPEG {
  jpeg_decompress_struct d{};
  FILE *fp=nullptr;
  jvirt_barray_ptr *a;
  JPEG(const char *fn){
    d.err=jpeg_std_error(&err);jpeg_create_decompress(&d);
    fp=fopen(fn,"rb");assert(fp);jpeg_stdio_src(&d,fp);jpeg_read_header(&d,TRUE);
    assert(d.image_width==W&&d.image_height==H&&d.max_h_samp_factor==2&&d.max_v_samp_factor==2);
  }
  JPEG(U* src,unsigned long n){
    d.err=jpeg_std_error(&err);jpeg_create_decompress(&d);jpeg_mem_src(&d,src,n);jpeg_read_header(&d,TRUE);
  }
  void read(){a=jpeg_read_coefficients(&d);}
  JBLOCKROW blocks(int c,int y,bool write){
    return (*d.mem->access_virt_barray)((j_common_ptr)&d,a[c],y,1,write)[0];
  }
  ~JPEG(){jpeg_finish_decompress(&d);jpeg_destroy_decompress(&d);if(fp)fclose(fp);}
};
struct Study{
  string k;int ox,oy,w,h;
  vector<U> art,mask;
  int base(int x,int y)const{return 3*((oy+y)*W+ox+x);}
  // Follow low-difference paths along each edge through roofs and tree crowns.
  void seam(bool horiz,bool flip,int lo,int hi) {
    int n=horiz?w:h,m=horiz?h:w;
    if (flip){int tmp=m-1-hi;hi=m-1-lo;lo=tmp;}
    auto loc=[=,this](int i,int j){int z=flip?m-1-j:j;return horiz?z*w+i:i*w+z;};
    vector<float> prev(m,0),val(m);
    vector<int> parent(n*m);
    for(int i=0;i<n;i++){
      for(int j=lo;j<=hi;j++){
        int idx=loc(i,j),s=base(idx%w,idx/w);
        float cost=0;
        for(int c=0;c<3;c++)cost+=abs(int(art[3*idx+c])-int(original[s+c]));
        cost+=.12f*abs(2*j-hi-lo);
        int best=j;
        for(int d=-2;d<=2;d++)if(j+d>=lo&&j+d<=hi&&prev[j+d]+abs(d)*3<prev[best]+abs(best-j)*3)best=j+d;
        val[j]=prev[best]+cost+abs(best-j)*3;parent[i*m+j]=best;
      }
      swap(prev,val);
    }
    int j=min_element(prev.begin()+lo,prev.begin()+hi+1)-prev.begin();
    for(int i=n-1;i>=0;i--){
      for(int z=0;z<=j+3;z++){
        int p=loc(i,z);
        mask[p]=min(mask[p],(U)roundf(255*ramp(j-2,j+3,z)));
      }
      j=parent[i*m+j];
    }
  }
  void draw(JPEG &city){
    art.resize(w*h*3);mask.assign(w*h,255);
    ifstream in("work/"+k+".rgb",ios::binary);in.read((char*)art.data(),art.size());assert(in.good());
    auto box=[&](int left,int right,int top,int bottom,int a,int b){
        seam(false,false,left,left+a);seam(false,true,right-a,right);
        seam(true,false,top,top+b);seam(true,true,bottom-b,bottom);};
    if(k=="10a")box(81,645,49,435,90,55);
    if(k=="10b")box(145,491,164,419,70,40);
    if(k=="10c")box(153,627,44,418,74,55);
    if(k=="10d")box(128,580,184,444,68,22);
    if(k=="11")box(46,1388,237,925,110,47);
    if(k=="16")box(48,1240,188,716,90,110);
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
      int p=y*w+x,src=base(x,y);
      float a=mask[p]/255.f;
      if(k=="12"){
        float t=hypotf((x-512.f)/310,(y-373.f)/168);
        a=ramp(1.23,.85,t);
      }
      if(k=="13"){
        // Do not extend the sandbars beyond the old wet margin. Mask the two
        // warm-coloured sand areas within the centre, excluding all the boats.
        bool area=(x>148&&x<345&&y>274&&y<335)||(x>355&&x<830&&y>332&&y<487);
        a=area?ramp(-20,-4,int(original[src])-int(original[src+2])):0;
      }
      if(k=="14"){
        // Follow the bend, taper into open water and stop before the house rows.
        float bank=.747*x-264+43*sin((x-286)*.0071)-25*sin((x-700)*.0029);
        float s=y-bank;
        a=ramp(-232,-116,s)*ramp(424,150,s)*ramp(18,131,min({x,w-x,y,h-y}));
      }
      if(k=="15"){
        float edge=644-104*ramp(470,790,x)-155*ramp(1080,1270,x);
        a=ramp(20,156,min(x,w-x))*ramp(118,290,y)*ramp(edge+150,edge+23,y);
      }
      if(k=="16")a*=max(ramp(210,354,y),ramp(720,1020,x));
      if(k=="10b"&&y<158)a=0;
      if(k=="10d"&&y<180)a=0;
      mask[p]=roundf(255*a);
      for(int c=0;c<3;c++){
        // Small colour correction at the join; retain the interior palette.
        float render=art[p*3+c],ori=original[src+c];
        if(k.substr(0,2)=="10")render=render*.94f+(c==0?3:c==1?6:10);
        if(k=="11"||k=="16")render=render*.97f+(c==0?1:c==1?4:8);
        if(k=="15")render=render*.88f+(c==0?14:c==1?16:17);
        art[p*3+c]=clamp(roundf(ori+a*(render-ori)),0.f,255.f);
      }
    }
    ofstream("work/"+k+".mask",ios::binary).write((char*)mask.data(),mask.size());
    int left=(ox+16)/16*16,top=(oy+16)/16*16;
    int width=(ox+w-1)/16*16-left,height=(oy+h-1)/16*16-top;
    U *buf=nullptr;unsigned long len=0;
    jpeg_compress_struct c{};c.err=jpeg_std_error(&err);jpeg_create_compress(&c);jpeg_mem_dest(&c,&buf,&len);
    c.image_width=width;c.image_height=height;c.input_components=3;c.in_color_space=JCS_RGB;
    jpeg_set_defaults(&c);jpeg_set_quality(&c,74,TRUE);
    for(int i=0;i<2;i++)assert(!memcmp(c.quant_tbl_ptrs[i]->quantval,city.d.quant_tbl_ptrs[i]->quantval,sizeof(c.quant_tbl_ptrs[i]->quantval)));
    jpeg_start_compress(&c,TRUE);
    for(int i=0;i<height;i++){
      U *row=&art[((i+top-oy)*w+left-ox)*3]; jpeg_write_scanlines(&c,&row,1);
    }
    jpeg_finish_compress(&c);jpeg_destroy_compress(&c);
    int changes=0;
    {
      JPEG insert(buf,len);insert.read();
      for(int i=0;i<height;i+=16)for(int j=0;j<width;j+=16){
        bool edit=false;
        for(int v=0;v<16&&!edit;v++){
          auto p=mask.begin()+(i+v+top-oy)*w+j+left-ox;
          edit=any_of(p,p+16,[](U a){return a>0;});
        }
        if(!edit)continue;
        changes++;
        for(int ch=0;ch<3;ch++){
          int s=ch==0?8:16;
          for(int y=0;y<16;y+=s){
            auto row=city.blocks(ch,(i+top+y)/s,true);
            auto newrow=insert.blocks(ch,(i+y)/s,false);
            memcpy(&row[(j+left)/s],&newrow[j/s],(16/s)*sizeof(JBLOCK));
          }
        }
      }
    }
    free(buf);cout<<k<<' '<<changes<<" coding units\n";
  }
};
int main(int argc,char**argv){
  assert(argc==3);
  {
    JPEG j(argv[1]);jpeg_start_decompress(&j.d);
    for(int i=0;i<H;i++){U *p=original.data()+i*W*3;jpeg_read_scanlines(&j.d,&p,1);}
  }
  JPEG city(argv[1]); city.read();
  ifstream file("art/areas.tsv");Study s;int count=0;
  while(file>>s.k>>s.ox>>s.oy>>s.w>>s.h){s.draw(city);count++;}
  assert(count==10);
  FILE *out=fopen(argv[2],"wb");assert(out);
  jpeg_compress_struct d{};d.err=jpeg_std_error(&err);jpeg_create_compress(&d);jpeg_stdio_dest(&d,out);
  jpeg_copy_critical_parameters(&city.d,&d);
  jpeg_write_coefficients(&d,city.a);
  jpeg_finish_compress(&d);jpeg_destroy_compress(&d);fclose(out);
}
