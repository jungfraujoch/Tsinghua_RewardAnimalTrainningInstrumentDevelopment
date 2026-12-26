import csv
from pathlib import Path
with open('../柜门采购核验/BOM.csv',encoding='utf-8-sig') as f:
 t=list(csv.reader(f))
rows=[r for r in t if r[0]!='插销']
for r in rows:
 if r[0]=='合页' and r[3]=='只':r[7]+=' 页面券后2.30，优惠按结算。'
 if r[0]=='把手':r[7]+=' 模型暂按M5×14。'
def add(n,s,q,u,p,d,a,i,k):
 rows.append([n,s,str(q),u,str(p),f'{p*q:.2f}',str(d),a,f'https://item.taobao.com/item.htm?id={i}&skuId={k}',rows[1][-1]])
add('上下分度销','维奇 VCN232-C-6-6 自锁型',2,'只',15,5,'左门上下各一，销径6，行程6，法兰孔距30。到货复测退销高度。',571006015951,3722425864010)
add('横梁接收板','304板 100×100×2',1,'片',7.28,0,'加工46×60两件，接收孔Ø8。上横梁下槽和下横梁上槽各一。',741793918144,5118221149196)
add('门侧阶梯托板','304板 100×100×5',1,'片',13.30,0,'双面铣46×60两件，前厚2后厚4.5。每件2×M4通牙。确认毛坯余量。',741793918144,5503115740868)
add('四板入槽','欧标20 M4预置滑块 100只',1,'包',2.4,0,'用8只，宽10，颈宽6高1.2，总高4.5。封框前预装。',745331101766,5138695816966)
add('四板入槽','M4×8 内六角沉头 50只',1,'包',1.97,0,'用8只，板外侧沉头齐平。运费合并计入M6×10。',691233972707,4911299964168)
add('销座固定','M4×10 内六角沉头 50只',1,'包',2.11,0,'用4只，含头修至8.9并去毛刺，按实测法兰调长，末端不得凸出。运费合并计入M6×10。',691233972707,4911299964169)
assert len(rows)==19
with open('R3采购BOM.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
cost,ship=[round(sum(float(r[i]) for r in rows[1:]),2) for i in (5,6)]
print(cost,ship,cost+ship)
