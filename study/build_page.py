t=open('study/page_template.html',encoding='utf-8').read();d=open('study/page_data.json').read()
assert t.count('/*DATA*/null')==1
open('bursts.html','w',encoding='utf-8').write(t.replace('/*DATA*/null',d))
