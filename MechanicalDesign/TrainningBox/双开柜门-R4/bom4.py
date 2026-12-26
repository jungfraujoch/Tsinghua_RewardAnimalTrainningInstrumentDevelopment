import csv
from pathlib import Path
with open('../双开柜门-R3/R3采购BOM.csv',encoding='utf-8-sig') as f:
 rows=list(csv.reader(f))[:13]
assert rows[-1][0]=='护角'
for r in rows[1:]:
 r[-1]+='（沿用同日R3核验）'
 if r[0]=='护角':r[7]+=' 避开左门中缝竖梁正面槽及滑舌。'
 if r[0]=='端盖':r[7]+=' 不得高于竖梁正面。'
rows.append(['上下外置插销','YHT 宇昊通 银白-欧标20 定位插销 6063-T5',2,'套','9.90','19.80','0','每套含导轨、滑舌及推钮、扣座、3颗M4×8内六角沉头和3只欧标20M4 T母。卖家确认弧形片定位，前后各18，总行程36。扣座长20孔居中。上下镜像装于左门中缝侧正面。','https://item.taobao.com/item.htm?id=1019553707123&skuId=6197004351051','2026-12-22 数量2有货 北京海淀免运费'])
assert len(rows)==14 and len(set(r[8] for r in rows))==14
with open('R4采购BOM.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
cost,ship=[round(sum(float(r[i]) for r in rows[1:]),2) for i in (5,6)]
print(cost,ship,cost+ship)


