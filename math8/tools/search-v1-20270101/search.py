#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""八上数学题库检索助教（命令行）。用法：
  python3 search.py "题干文字（尽量含选项/小问）" [-k 5]
  python3 search.py --id WH-16            # 按编号看题与同类题
只需标准库。数据：all_v5_20261217.json（394题，均已两次独立验算）。"""
import sys
from core import *
TOPIC={'M-将军饮马':'jjym/v1-20261015','M-分类讨论等腰':'topics/fenlei-v1-20261219','M-分类讨论直角':'topics/fenlei-v1-20261219','M-动点问题':'topics/fenlei-v1-20261219','M-手拉手(旋转全等)':'topics/shoulashou-v1-20261220','M-一线三等角(K型)':'topics/kxing-v1-20261221','M-角平分线对称构造':'topics/jiaopingfen-v1-20261222','M-角平分线+平行出等腰':'topics/jiaopingfen-v1-20261222','M-折叠勾股方程':'topics/zhedie-v1-20261223','M-面积法':'topics/mianji-v1-20261224','M-等积/等腰三线合一构造':'topics/mianji-v1-20261224','M-倍长中线':'topics/jiebu-v1-20261225','M-截长补短':'topics/jiebu-v1-20261225','M-弦图/赵爽':'topics/zhaoshuang-v1-20261226','M-含参整数解数轴法':'topics/hanshu-bds-v1-20261227','M-方案设计':'topics/bdsyy-v1-20261228','M-尺规作图':'topics/zuotu-v1-20261229','M-网格作图':'topics/zuotu-v1-20261229','M-规律探究':'topics/xindingyi-v1-20261231','M-新定义':'topics/xindingyi-v1-20261231','M-程序框图':'topics/xindingyi-v1-20261231','E-命题真假反例':'topics/mingti-v1-20261230'}
def show(ix,i,sc=None):
    x=ix.d[i];n=ix.names
    print('='*60);print('%s  %s 第%s题(%s分,%s)  难度%s%s'%(x['id'],x['source'],x['qno'],x['score'],x['type'],x['difficulty'],'  相关度%.2f'%sc if sc is not None else ''))
    print(x['stem']);[print('  ',o) for o in x['options']]
    print('答案：',x['answer']);print('思路：',x['idea'])
    print('知识点：','、'.join(n.get(k,k) for k in x['kp']));print('模型：','、'.join(n.get(k,k) for k in x['models']) or '—');print('易错：','、'.join(n.get(k,k) for k in x['pitfalls']) or '—')
    if x.get('also_in'): print('同题另见：',', '.join(x['also_in']))
    if x.get('fig'): print('含图：work/kb_midterm/'+x['fig'])
    tp=sorted(set(TOPIC[k] for k in x['models']+x['pitfalls'] if k in TOPIC))
    for t in tp: print('专题精讲：https://fiona939-maker.github.io/math8/'+t+'/index.html')
    print('解析：');[print('  ',k+1,s) for k,s in enumerate(x['solution'])]
def main():
    a=sys.argv[1:];k=5
    if '-k' in a: j=a.index('-k');k=int(a[j+1]);del a[j:j+2]
    ix=Index()
    if a and a[0]=='--id':
        i=[y['id'] for y in ix.d].index(a[1]);show(ix,i)
        print('\n—— 同类题 ——')
        for s,j in ix.similar(i,k): print(ix.d[j]['id'],'难度',ix.d[j]['difficulty'],ix.d[j]['stem'][:50])
        return
    q=' '.join(a);r=ix.search(q,k)
    for s,j in r: show(ix,j,s)
    print('\n—— 与最佳命中同类的题 ——')
    for s,j in ix.similar(r[0][1],k): print(ix.d[j]['id'],'难度',ix.d[j]['difficulty'],ix.d[j]['stem'][:50])
if __name__=='__main__': main()
