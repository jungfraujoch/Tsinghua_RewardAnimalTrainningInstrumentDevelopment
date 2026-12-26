from pathlib import Path
def readp(n):return Path(n+'.py').read_text('utf-8-sig')
s=readp('doors').replace("n='R5_'+k","n='R5B_'+k")
s=s[:s.index('   pos=(x,y,-25-z)')]+'   continue\n'+s[s.index('  elif not fixed and'):]
s=s.replace('3 if fixed else 21 if l else 5','0 if fixed else 5').split("if __name__")[0]
t=readp('final5')
s+='\nfrom assemble import scan\n'+t[t.index('from sw_assembly'):t.index('def bias')]+t[t.index('def counts'):]
s=s.replace("cp(file('R5_整机试装' if whole else 'R5_双开柜门总成',True),p,[])","cp(file('R5_整机副本' if whole else 'R5_双开柜门总成',True),p,[(file('R5_'+k,True),file('R5B_'+k,True)) for k in ['固定五金','左门扇']])").replace(' if whole:bias(d)',' resources()')
s=s.replace("16,-337.5,-46.2+t),Y","16,-362.5,-46.2+t),A").replace("16,-329.9,-114.2+t),Y","16,-370.1,-114.2+t),A")
s=s.replace('  for t in [18,-18]:','  A=(-1,0,0,0,0,-1,0,-1,0)\n  for t in [18,-18]:')
s=s.replace("  main('R5_整机副本',True)\n  main('R5_双开柜门',False)","  resources()\n  for k in ['左门扇','固定五金']:rebuild5(k)\n  main('R5B_双开柜门',False)\n  main('R5B_整机副本',True)")
Path('R5B.py').write_text(s,'utf8')
