"""R35.1 只读交叉检查。Python 3.9+，标准库。不导入生成脚本。"""
from pathlib import Path
import itertools
import json
import math
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
data = next((x / "data" for x in (root.parent / "src", root.parent, root) if (x / "data/frame.json").is_file()), None)
if data is None:
    raise SystemExit("请将审查脚本放在与 src 同级的 qa 目录，或 data 同级的 qa 目录。")
frame = json.loads((data / "frame.json").read_text(encoding="utf-8"))
P = frame["points"]
W = [p["world"] for p in P]
B = [p["home"] for p in P]
V = [p["observed"] for p in P]
R = [p["reader"]["home"] for p in P]
F = [i for i,p in enumerate(P) if p["role"] == "fit"]
C = [i for i,p in enumerate(P) if p["role"] == "check"]
assert F == [0,1,2,3] and C == [4,5,6,7]
def rms(pred, measured, ind):
    return math.sqrt(sum(math.dist(pred[i], measured[i])**2 for i in ind)/len(ind))

# 由两个截面（横街与北边）的水平比例和中心位置解二维有理函数。
def section(b):
    def mid(i,j):
        return tuple((x+y)/2 for x,y in zip(W[i]+list(b[i]),W[j]+list(b[j])))
    a,m,c,n = mid(2,3)
    A,M,D,N = mid(0,1)
    r = (b[3][0]-b[2][0])/(W[3][0]-W[2][0])
    s = (b[1][0]-b[0][0])/(W[1][0]-W[0][0])
    def f(pt):
        x,y = pt
        t = (y-m)/(M-m)
        w = (1-t)/r + t/s
        return ((x-(a*(1-t)+A*t) + c*(1-t)/r+D*t/s)/w,
                (n*(1-t)/r+N*t/s)/w)
    return f

# 用列主元消去求八参单应与六参仿射，均不调用主程序的相机或投影。
def solve(mat):
    n = len(mat)
    for j in range(n):
        k = max(range(j,n), key=lambda i: abs(mat[i][j]))
        mat[k],mat[j] = mat[j],mat[k]
        z = mat[j][j]
        assert abs(z)>1e-10
        mat[j] = [e/z for e in mat[j]]
        for i in range(n):
            if i==j:
                continue
            z = mat[i][j]
            mat[i] = [a-z*b for a,b in zip(mat[i],mat[j])]
    return [row[-1] for row in mat]

def refit(b, affine=False):
    rows = []
    for i in F:
        x,y = [v/1000 for v in W[i]]
        u,v = b[i]
        rows.extend([[x,y,1,0,0,0,-u*x,-u*y,u],[0,0,0,x,y,1,-v*x,-v*y,v]])
    if affine:
        # 解 (A^T A)h=A^T b
        cols = list(zip(*rows))
        mat = [[sum(a*b for a,b in zip(left,right)) for right in cols[:6]+cols[-1:]] for left in cols[:6]]
        h = solve(mat)+[0,0]
    else:
        h = solve(rows)
    result = []
    for pt in W:
        x,y = [v/1000 for v in pt]
        d = 1+h[6]*x+h[7]*y
        assert d>0
        result.append(((h[0]*x+h[1]*y+h[2])/d, (h[3]*x+h[4]*y+h[5])/d))
    return result

nom = list(map(section(B),W))
assert max(math.dist(p["projected"],q) for p,q in zip(P,nom)) < 1e-8
for field,obs in (("home",B),("observed",V)):
    for role,ind in (("fit",F),("check",C)):
        err = rms(nom,obs,ind)
        assert abs(err-frame["stats"][role+"_"+field]) < 0.005
        print(field,role,round(err,4))
    for p,q,r in zip(P,nom,obs):
        assert abs(p["error_"+field]-math.dist(q,r))<.0051
        assert all(abs((x-y)-z)<.0051 for x,y,z in zip(q,r,p["delta_"+field]))
w,h = frame["size"]
for pt,corner in zip(frame["bounds"],[(0,0),(w,0),(w,h),(0,h)]):
    assert math.dist(section(B)(pt),corner)<1e-8
T=ET.parse(data/"registration.svg").getroot()
assert T.get("viewBox") == f"0 0 {w} {h}"
ids = [node.get("id") for node in T.iter() if node.get("id")]
assert len(ids)==len(set(ids))
print("SVG layers",len(ids))
for key,obs in (("view",V),("home",B)):
    for role in ("check","scenario"):
        layer=T.find(f".//*[@id='l-{key}-{role}']")
        for i,p in enumerate(P):
            if p["role"]!=role:
                continue
            g=layer.find(f".//*[@data-key='{p['id']}']")
            xy=[(float(n.get("cx")),float(n.get("cy")))for n in g if n.tag.endswith("}circle")]
            assert len(xy)==2 and math.dist(xy[0],nom[i])<.0071 and math.dist(xy[1],obs[i])<.0071
for name,pred in (("主案",nom),("首页单应",refit(B)),("首页仿射",refit(B,True)),("复读单应",refit(R)),("直接配第三稿",refit(V))):
    print(name,"第三稿留出 RMS",round(rms(pred,V,C),2),"南岸 y",round(pred[-1][1],2))
    for i in C:
        print(P[i]["name"],*[round(a-b,2) for a,b in zip(pred[i],V[i])])

# 同一张图切换取景锚点，固定主案比例与方向，强制对齐第三稿阊阖门。
k=next(i for i,p in enumerate(P) if p['id']=='changhe')
at_gate=[(u-nom[k][0]+V[k][0],v-nom[k][1]+V[k][1])for u,v in nom]
print("锁定阊阖门后与第三稿四个轮廓点 RMS",round(rms(at_gate,V,F),2))
for i in C:
    print(P[i]["name"],*[round(a-b,2) for a,b in zip(at_gate[i],V[i])])
# 四点各向上、下、左、右扰动一个主观判读半径，共 256 组离散情形。
runs = []
for move in itertools.product([(-1,0),(1,0),(0,-1),(0,1)],repeat=len(F)):
    b=[(B[i][0]+dx*P[i]["reader"]["uncertainty"],B[i][1]+dy*P[i]["reader"]["uncertainty"]) for i,(dx,dy) in zip(F,move)]
    runs.append(refit(b))
print("单应扰动组数",len(runs),"以下为各点相对第三稿的 Δx, Δy 样本范围")
for i in C+[len(P)-1]:
    bounds = []
    for axis in (0,1):
        a = [v[i][axis]-V[i][axis] for v in runs]
        bounds.append((round(min(a),1),round(max(a),1)))
    print(P[i]["name"], *bounds)
print("扰动单应模型永桥南端越出下框的组数", sum(run[-1][1]>h for run in runs))
for name,q in (("首页",B),("第三稿",V),("主案",nom),("首页单应",refit(B)),("首页仿射",refit(B,True))):
    print(name,"阊阖门与太极殿纵距",round(q[5][1]-q[4][1],2),"阊阖门与塔基横距",round(q[5][0]-q[6][0],2),"塔基与寺南门纵距",round(q[7][1]-q[6][1],2))
