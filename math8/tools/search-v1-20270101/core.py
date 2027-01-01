# -*- coding: utf-8 -*-
# 题库检索核心（仅标准库）。分词：归一化后取单字+相邻二字（bigram），TF-IDF 余弦 + 关键词加权。
import json, math, re, unicodedata
R='/workspace/projects/6b091e76-11bf-43e6-9230-ed78e2266f2a'
D=R+'/work/kb_midterm/data/'
PUNCT=re.compile(r'[\s\u3000，。、；：！？（）()\[\]{}「」《》“”‘’,.;:!?\'"·…—\-_/\\|{}$^~`]+')
MAPS={'＜':'<','＞':'>','−':'-','﹣':'-','－':'-','×':'*','÷':'/','≤':'≤','≥':'≥','△':'△','∠':'∠'}
def norm(s):
    s=unicodedata.normalize('NFKC',s or '')
    s=s.replace('（图）','').replace('如图','').replace('．','')
    s=s.replace('−','-').replace('≦','≤').replace('≧','≥').replace('⩽','≤').replace('⩾','≥')
    s=s.replace('\\leq','≤').replace('\\geq','≥')
    return PUNCT.sub('',s)
def toks(s):
    s=norm(s)
    t=list(s)
    t+= [s[i:i+2] for i in range(len(s)-1)]
    return t
def doc_text(x):
    return (x['stem']+' '+' '.join(x['options'])+' '+' '.join(x.get('sub') or []))
def load():
    d=json.load(open(D+'all_v5_20261217.json'))
    c=json.load(open(D+'cards_v5_20261218.json'))
    names={n['id']:n['name'] for n in c['nodes']}
    return d,names
ALIAS={
'M-折叠勾股方程':['折叠','翻折','折痕','对折','落在'],'M-将军饮马':['饮马','最短','周长最小','路径最','对称点'],
'M-手拉手(旋转全等)':['手拉手','旋转','绕点'],'M-一线三等角(K型)':['一线三等角','K型','三垂直','一线三'],
'M-角平分线对称构造':['角平分线','平分','截取','对称'],'M-角平分线+平行出等腰':['平行','角平分线'],
'M-倍长中线':['中线','倍长','延长'],'M-截长补短':['截长','补短','线段和差','AB+','延长'],
'M-面积法':['面积','高','等积'],'M-弦图/赵爽':['弦图','赵爽','四个全等的直角三角形'],
'M-分类讨论等腰':['等腰','分类','若△','是等腰三角形'],'M-分类讨论直角':['直角三角形时','为直角三角形','分类'],
'M-动点问题':['动点','运动','秒','速度','t秒'],'M-含参整数解数轴法':['整数解','恰有','含参','参数'],
'M-方案设计':['方案','购买','最省','租车','利润'],'M-新定义':['定义','新运算','规定','称为'],
'M-规律探究':['规律','第n','依次','按此'],'M-尺规作图':['尺规','作图','作法'],'M-网格作图':['网格','格点'],
'K3.5b':['整数解'],'K3.5c':['含参','参数','关于x的不等式','恰有'],'K2.7c':['折叠','最短路径','梯子','勾股'],
'K4.1':['平面直角坐标系','象限','坐标','关于x轴','关于y轴'],'K1.6':['垂直平分线'],'K1.7':['角平分线'],
'K2.6b':['斜边上的中线','中点'],'K2.6c':['30°','含30'],'K2.7b':['是直角三角形吗','判断','逆定理'],
'K1.2':['命题','真命题','假命题','反例'],'K2.5':['逆命题','逆定理'],'K3.2':['不等式的性质','若a>b','若a<b','不一定成立','一定成立'],
'K2.3':['等腰','三线合一','底角','顶角'],'K2.4e':['等边三角形'],'K2.8':['HL','斜边、直角边'],'K1.1a':['三边','第三边'],
}
class Index:
    def __init__(s):
        s.d,s.names=load()
        s.tf=[];df={}
        for x in s.d:
            t={}
            for w in toks(doc_text(x)): t[w]=t.get(w,0)+1
            s.tf.append(t)
            for w in t: df[w]=df.get(w,0)+1
        N=len(s.d);s.N=N
        s.idf={w:math.log(1+N/(1+n)) for w,n in df.items()}
        s.vec=[];s.nrm=[]
        for t in s.tf:
            v={w:(1+math.log(c))*s.idf[w] for w,c in t.items()}
            s.vec.append(v);s.nrm.append(math.sqrt(sum(a*a for a in v.values())) or 1)
        s.kwtab=[];s.kid=[]  # 关键词表：名称 -> 题目下标集合
        for i,x in enumerate(s.d):
            ids=x['kp']+x['models']+x['pitfalls'];s.kid.append(ids)
            labs=[s.names.get(k,k) for k in ids]
            s.kwtab.append(labs)
    def search(s,q,k=5):
        qt={}
        for w in toks(q): qt[w]=qt.get(w,0)+1
        qv={w:(1+math.log(c))*s.idf.get(w,math.log(1+s.N)) for w,c in qt.items()}
        qn=math.sqrt(sum(a*a for a in qv.values())) or 1
        nq=norm(q);res=[]
        for i,x in enumerate(s.d):
            dot=sum(a*s.vec[i].get(w,0) for w,a in qv.items())
            sc=dot/(qn*s.nrm[i])
            # 关键词加权：查询里直接出现知识点/模型/易错点名称
            b=0
            for lid,lab in zip(s.kid[i],s.kwtab[i]):
                if len(lab)>=3 and norm(lab) in nq: b+=0.25
                else:
                    for a in ALIAS.get(lid,[]):
                        if norm(a) in nq: b+=0.12;break
            sc+=min(b,0.4)
            res.append((sc,i))
        res.sort(key=lambda r:-r[0])
        return res[:k]
    def similar(s,i,k=5):
        x=s.d[i];A=set(x['kp']+x['models']);out=[]
        dup=set([x['id']]+list(x.get('also_in') or []))
        for j,y in enumerate(s.d):
            if y['id'] in dup or j==i: continue
            B=set(y['kp']+y['models'])
            if not A or not B: continue
            jac=len(A&B)/len(A|B)
            mm=len(set(x['models'])&set(y['models']))
            sc=jac+0.3*mm-0.05*abs(x['difficulty']-y['difficulty'])
            out.append((sc,j))
        out.sort(key=lambda r:-r[0]);return out[:k]
