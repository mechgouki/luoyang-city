// Read native packed RGB from stdin. Write 8 x 8 independent WebP details.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <stdexcept>
extern "C" size_t WebPEncodeRGB(const unsigned char *, int, int, int, float, unsigned char**);
extern "C" void WebPFree(void *);
int main(int argc,char**argv){
    if(argc!=3)return 2;
    std::vector<unsigned char> rgb(15360*8640*3);
    if(fread(rgb.data(),1,rgb.size(),stdin)!=rgb.size())return 3;
    const float q=std::atof(argv[2]);
    #pragma omp parallel for schedule(dynamic,1)
    for(int k=0;k<64;k++){
        char path[1024];
        snprintf(path,sizeof path,"%s/%02d.webp",argv[1],k);
        unsigned char *out=nullptr;
        auto src=rgb.data()+3*((k%8)*1920+(k/8)*1080*15360);
        auto size=WebPEncodeRGB(src,1920,1080,15360*3,q,&out);
        auto f=fopen(path,"wb");
        if(!f||!size||fwrite(out,1,size,f)!=size||fclose(f))std::abort();
        WebPFree(out);
    }
}
