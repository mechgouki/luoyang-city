#define main legacy
#include "../art/compose.cpp"
#undef main
// Solve for the projected pagoda and its cast shadow over two neutral surfaces.
int main(){
    const int w=840,h=840;
    std::vector<unsigned char> plane(w*h*4);
    // 6890-6830 = 60;4010? crop origin 4040. source area units 350 x 350.
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        float x=6890+(i+.5f)/2.4f,y=4040+(j+.5f)/2.4f;
        C black=upper(grey(0),x,y),white=upper(grey(255),x,y);
        float alpha=1-(white-black).l()/255.f;
        if(alpha<.002)continue;
        C paint=grade(black*(1/alpha),.946f,-.8f)+grey(4.8f*(hash2(144+i,3840+j,639)-.5f));
        auto a=&plane[4*(i+j*w)];a[0]=pack(paint.r);a[1]=pack(paint.g);a[2]=pack(paint.b);a[3]=pack(alpha*255.f);
    }
    return fwrite(plane.data(),1,plane.size(),stdout)==plane.size()?0:1;
}
