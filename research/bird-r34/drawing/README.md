# R34 二维制图原稿

直接打开解压后的 Luoyang_R34.svg 可在 Inkscape 的图层面板编辑。程序只在重画时需要。使用 Python 3、NumPy、SciPy、Matplotlib 与 C++17，绘制器链接 librsvg、Cairo 及 libwebp。二进制文件在不同平台可能有压缩差异。

从解压目录执行以下命令。data 含两份冻结底图。仓库中运行可将 data 换成已构建的 _site。

```sh
python drawing/bird.py data ink
python drawing/combine.py ink Luoyang_R34.svg
g++ -O3 -std=c++17 drawing/paint.cpp -o painter -l:librsvg-2.so.2 -l:libcairo.so.2 -l:libwebp.so.7 -l:libgio-2.0.so.0 -l:libgobject-2.0.so.0 -l:libglib-2.0.so.0
./painter --large --list ink/layers.txt --width 9600 --png Luoyang_R34.png --webp panorama.webp --quality 91
./painter --large --list ink/layers.txt --width 3072 --layers all --quality 86
./painter --large --list ink/layers.txt --width 1920 --viewbox 3730 1310 2240 1260 --layers axis --quality 90
./painter --large --list ink/layers.txt --width 1536 --viewbox 4224 2056 576 324 --layers tower --quality 93
./painter --large --list ink/layers.txt --width 1536 --viewbox 4055 3280 800 450 --layers bridge --quality 90
```

未平移来自 R32 的控制点。R32 和 R33.8 文件都携带构建提交号，恢复打印底稿时仅还原该字段，再对文件逐字节核验。美术画意稿独立于此程序，不能用于配准。
