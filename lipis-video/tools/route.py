import json,math,heapq,sys
import xml.etree.ElementTree as ET
r=ET.parse('geo/map.osm').getroot()
N={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in r.iter('node')}
def d(a,b):
    return 6371*math.hypot(math.radians(a[0]-b[0]),math.radians(a[1]-b[1])*math.cos(math.radians(4)))
G={};names={}
for w in r.iter('way'):
    t={x.get('k'):x.get('v') for x in w.iter('tag')}
    if t.get('power') in('substation','line') or 'roundabout' in t.get('junction',''): print(t, N.get(w.find('nd').get('ref')))
    h=t.get('highway')
    if h not in('trunk','primary','secondary','tertiary','unclassified','residential','trunk_link','primary_link'):continue
    nd=[x.get('ref') for x in w.iter('nd')]; nd=[x for x in nd if x in N]
    for a,b in zip(nd,nd[1:]):
        c=d(N[a],N[b]);G.setdefault(a,[]).append((b,c));G.setdefault(b,[]).append((a,c));names[(a,b)]=names[(b,a)]=(t.get('ref'),t.get('name'))
near=lambda p:min(G,key=lambda k:d(N[k],p))
s=near((4.0396,101.9554))
D={s:0};P={};q=[(0,s)]
while q:
    c,u=heapq.heappop(q)
    if c>D[u]:continue
    for v,w in G[u]:
        if c+w<D.get(v,9e9):D[v]=c+w;P[v]=u;heapq.heappush(q,(c+w,v))
# candidates on Jerantut road nearest 6 km
c=[(abs(D[a]-6),a) for (a,b),n in names.items() if n[1] and 'Jerantut' in n[1] and a in D]
print(sorted({n for n in names.values() if n[0]},key=str)); print('min dist to Jerantut road',min(D[a] for _,a in c))
e=min(c)[1];path=[e]
while path[-1]!=s:path.append(P[path[-1]])
path=[N[x] for x in path[::-1]];print(D[e],path[0],path[-1],len(path));json.dump(path,open('geo/route.json','w'))
D={};P={}
def dj(s):
    D={s:0};P={};q=[(0,s)]
    while q:
        c,u=heapq.heappop(q)
        if c>D[u]:continue
        for v,w in G[u]:
            if c+w<D.get(v,9e9):D[v]=c+w;P[v]=u;heapq.heappush(q,(c+w,v))
    return D,P
def bt(P,s,e):
    p=[e]
    while p[-1]!=s:p.append(P[p[-1]])
    return p[::-1]
s=near((4.0268,101.9643));rb=near((4.01336,101.9724))
D,P=dj(s);a=bt(P,s,rb);D2,P2=dj(rb)
on64=[x for (x,y),n in names.items() if n[0]=='64' and N[x][1]>101.9724 and x in D2]
e=min(on64,key=lambda x:abs(D2[x]-3));b=bt(P2,rb,e)
print('PMU->bulatan',D[rb],'bulatan->KM3',D2[e],'end',N[e])
json.dump({'a':[N[x] for x in a],'b':[N[x] for x in b[1:]]},open('geo/route.json','w'))
