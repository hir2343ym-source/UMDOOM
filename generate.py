from pathlib import Path
from collections import defaultdict
import math,functools
out=Path(__file__).resolve().parent
M=[
"###############",
"#A....#E#....B#",
"#.##..#G#..##.#",
"#..#..#.#..#..#",
"##.##.....##.##",
"#..T...H...T..#",
"#.###.#.#.###.#",
"#...#T#.#T#...#",
"#.H...#.#...H.#",
"###.###T###.###",
"#.....#.#.....#",
"#.###.....###.#",
"#..T..#.#..T..#",
"#.....#S#.....#",
"###############"]
W=len(M)
assert all(len(row)==W for row in M)
dirs=[-W,1,W,-1]
def tile(p):return M[p//W][p%W]
cells=[i for i in range(W*W) if tile(i)!='#']
def find(c):return next(i for i in cells if tile(i)==c)
objs=[p for p in cells if tile(p) in 'HTGABE']
enemies=[p for p in objs if tile(p) in 'TG']
boss=find('G')
lines=['어떻게']
labels={}
def L(s):
    assert s not in labels,s
    labels[s]=len(lines)+1
def emit(s):lines.append(s)
def dots(i):return '.'*i if i>=0 else ','*(-i)
def v(i,n=0):return '어'*i+dots(n)
def setv(i,x):emit('어'*(i-1)+'엄'+(dots(x) if isinstance(x,int) else x))
def jump(s):emit('준@'+str(s))
def go(i):emit('준'+v(i))
def test(i,n,s):emit('동탄'+v(i,-n)+'?준@'+str(s))
def assign(i,n,j,x):emit('동탄'+v(i,-n)+'?'+'어'*(j-1)+'엄'+(dots(x) if isinstance(x,int) else x))
def call(label,reg):
    ret='rt'+str(len(lines))
    setv(reg,'@'+ret)
    jump(label)
    L(ret)
# Map lookup. Each cell is two consecutive instructions, addressed by 2*(id+1).
hit,miss,pos,dr,cmd,hp,ammo,keys,kills,target,cool,weapon,msg,shot,back,sret,ret,old,damage,stage,tmp,attacker,aux=range(12,35)
var={p:35+i for i,p in enumerate(objs)}
const=[32,48,64,96,128,192,256,384,512,720,1000]
# 1-based line number 4+2*id; 0 is a wall
emit('준'+dots(454))
emit('')
for i in range(W*W):
    assert len(lines)+1==4+i*2
    go(hit if tile(i)=='#' else miss)
    emit('')
# compact constants
@functools.lru_cache(None)
def ch(n):
    z=dots(n)
    for i,c in enumerate(const,1):
        a=v(i,n-c)
        if len(a.encode())<len(z.encode()):z=a
    for d in range(2,13):
        if n%d==0:
            a=ch(n//d)+' '+dots(d)
            if len(a.encode())<len(z.encode()):z=a
    return z
def text(s):
    for c in s:emit('식'+ch(ord(c))+'ㅋ')
def num(i):emit('식'+v(i)+'!')
esc='\033['
def at(y,x):return f'{esc}{y};{x}H'
def fg(c):return f'{esc}38;5;{c}m'
def bg(c):return f'{esc}48;5;{c}m'
reset=esc+'0m'
clear=esc+'2J'+esc+'H'
amber=fg(221);red=fg(203);ice=fg(87);pale=fg(255);grey=fg(245)
def put(y,x,s):text(at(y,x)+s)
def prompt():setv(cmd,'식?')
def query(offset,a,b):
    setv(hit,'@'+a);setv(miss,'@'+b)
    emit('준'+v(pos,offset+2)+' ..')
L('boot')
for i,c in enumerate(const,1):setv(i,c)
L('start')
for i,x in [(pos,find('S')),(dr,0),(hp,100),(ammo,8),(keys,0),(kills,0),(weapon,0),(cool,0),(attacker,0),(msg,0),(shot,0),(damage,0)]:setv(i,x)
for p,i in var.items():setv(i,7 if p==boss else 2 if p in enemies else 1)
jump('scan')
# ray traversal, DDA plane width 1.92; one sample per two console cells
textures={}
def texname(d,u,side):
    h=max(1,min(10,int(10.3/d+.5)))
    u=int(u*8)%8
    if h<=3:u=[0,1,1,2,2,1,1,0][u]
    key=h,u,side
    if key not in textures:textures[key]='tex'+str(len(textures))
    return textures[key]
L('walls')
for i in range(4):test(dr,i,'face'+str(i))
for i in range(4):
    L('face'+str(i))
    for col in range(39):
        # send cursor to correct start column
        put(2,1+col*2,'')
        end=f'next{i}.{col}'
        setv(back,'@'+end)
        slope=(col-19)/20.3
        x=y=0
        for k in range(32):
            side=bool(slope and (abs(x)+.5)/abs(slope)<y+.5)
            if side:
                d=(abs(x)+.5)/abs(slope
                )
                x+=1 if slope>0 else -1
                u=(d+.5)%1
            else:
                d=y+.5
                y+=1
                u=(d*slope+.5)%1
            offset=y*dirs[i]+x*dirs[(i+1)%4]
            dest=texname(d,u,side)
            if d>=12.5:
                jump(dest);break
            lab=f'dda{i}.{col}.{k}'
            query(offset,dest,lab)
            L(lab)
        L(end)
    go(ret)
print('dda',len(lines),len(textures))
# opaque slabs, patterned panels and edge lights
for (h,u,side),name in textures.items():
    L(name)
    top=10-h
    if top:text(esc+str(top)+'B')
    last=None
    text(bg(234 if side else 235))
    for row in range(2*h):
        t=int((row+.5)*20/(2*h))
        c=([240,242,244,246] if side else [94,130,166,209])[int(h>2)+int(h>4)+int(h>7)]
        pat=['||','::','==','//','//','==','::','||'][u]
        if t in [0,19]:pat='==';c=239
        elif t in [1,2]:pat='__';c=251 if u in [2,3,4,5] else 240
        elif t in [16,17,18]:pat='//';c=214 if u%2 else 238
        elif u in [0,7]:pat='|:' if u==0 else ':|';c=240 if side else 95
        elif t in [5,14]:pat='--'
        elif u in [1,6]:pat='[]' if t%4==0 else '||'
        elif 7<=t<=11:
            pat='##' if u in (3,4) else '=='
            if u in (3,4):c=81 if side else 202
        else:pat='..' if (u+t)%2 else '::'
        if h<=2:c=239 if side else 95
        if last!=c:text(fg(c));last=c
        text(pat)
        if row!=2*h-1:text('\b\b'+esc+'B')
    go(back)
print('textures',len(lines))

# Visibility sets for stationary defenses and pickups
def visible(p,d,q):
    xx=q%W-p%W;yy=q//W-p//W
    for _ in range(d):xx,yy=yy,-xx
    f=-yy
    if f<1 or f>7 or abs(xx)>=f*.96:return
    for j in range(1,100):
        a=xx*j/100;b=f*j/100
        if tile(p+round(a)*dirs[(d+1)%4]+round(b)*dirs[d])=='#':return
    return f,xx
views={}
for p in cells:
    for d in range(4):
        views[p,d]=sorted([(r[0],r[1],q) for q in objs if (r:=visible(p,d,q))],reverse=True)
L('scan')
setv(target,0);setv(old,v(attacker));setv(attacker,0)
for p in cells:test(pos,p,'cell'+str(p))
for p in cells:
    L('cell'+str(p))
    threats=sorted((f,q,d) for d in range(4) for f,x,q in views[p,d] if not x and q in enemies and f<=5)
    for f,q,az in threats[::-1]:
        tail=f'skip{p}-{q}'
        test(var[q],0,tail)
        setv(attacker,var[q]);setv(aux,az)
        L(tail)
    for d in range(4):test(dr,d,f'draw{p}-{d}')
sprites={}
for (p,d),view in views.items():
    L(f'draw{p}-{d}')
    for f,x,q in view:
        if not x and q in enemies:
            test(var[q],0,f'hide{p}-{d}-{q}')
            setv(target,var[q])
            L(f'hide{p}-{d}-{q}')
    setv(sret,f'@vis{p}-{d}')
    jump('tick')
    L(f'vis{p}-{d}')
    for f,x,q in view:
        kind=tile(q)
        key=kind,min(f,5),round(40.6*x/f)
        if key not in sprites:sprites[key]='obj'+str(len(sprites))
        test(var[q],0,f'inv{p}-{d}-{q}')
        call(sprites[key],back)
        L(f'inv{p}-{d}-{q}')
    jump('gun')
print('views',len(lines),len(sprites))
for (kind,f,x),name in sprites.items():
    L(name)
    if kind in 'TG':
        c=203 if kind=='T' else 213
        art=[
        [r'    ^           ^    ',r'    |\   ___   /|    ',r'    |#\-#####-/#|    ',r'  __]###=====###[__  ',r' /###+--_____--+###\ ',r'|##| /==O===O==\ |##|',r'|##| \____V____/ |##|',r' \###[##-----##]###/ ',r'  |##|\=|###|=/|##|  ',r' /===\ \|###|/ /===\ ',r' |(o)| |=====| |(o)| ',r' \===/ /#| |#\ \===/ ',r'      /##| |##\      ',r'     [###] [###]     ',r'    /____| |____\    '],
        [r'  ^ ___ ^  ',r' /#V###V#\ ',r'[##=====##]',r'|#(o===o)#|',r' \##-V-##/ ',r'(O)|###|(O)',r'   /=|=\   ',r'  /__|__\  '],
        [r'^_#_^',r'/#####'+chr(92),r'[o===o]',r'O|###|O',r' /| |\ '],
        [r'\#^#/',r'[o=o]',r'O###O',r'/| |'+chr(92)],
        [r'\V/',r'o#o',r'/H'+chr(92)]][f-1]
        if kind=='G':art=['/!'+('-'*len(art[0]))+'!'+chr(92)]+art
    elif kind=='E':
        c=82
        art=[['+=============+','| >>> OUT >>> |','|------|------|','| >>>  |  <<< |','| >>>  |  <<< |','| >>>  |  <<< |','|______|______|'],['[ OUT ]','|>>|<<|','|>>|<<|','|__|__|'],['[OUT]','>|<']][min(2,f-1)]
    else:
        c={'H':118,'A':87,'B':221}[kind]
        z='+' if kind=='H' else kind
        art=[['  _____  ',' /_____\\ ','|::   ::|','|:  '+z+'  :|','|:_____ :|',' \\_____/ '],[' ___ ','[ '+z+' ]',' \\_/ '],['['+z+']']][min(2,f-1)]
    y=11+round(8/f)-len(art)+1
    text(bg(233)+fg(c))
    for j,line in enumerate(art):
        start=40+x-len(line)//2
        line=line[max(0,1-start):79-start]
        start=max(1,start)
        if not line.strip():continue
        start+=len(line)-len(line.lstrip())
        line=line.strip()
        if 'o' in line or 'O' in line:line=amber+line+fg(c)
        put(y+j,start,line)
    text(reset)
    go(back)
# danger tick
L('tick')
setv(damage,0)
test(attacker,0,'safe')
for p in enemies:test(attacker,var[p],'check'+str(p))
for p in enemies:
    L('check'+str(p))
    test(old,var[p],'count')
    setv(cool,3 if p!=boss else 2)
    jump('frame')
L('safe');setv(cool,0);jump('frame')
L('count')
setv(cool,v(cool,-1))
test(cool,0,'hurt');jump('frame')
L('hurt')
setv(hp,v(hp,-10));setv(damage,1);setv(cool,3)
assign(attacker,var[boss],cool,2)
test(hp,0,'dead')
L('frame')
text(reset+clear)
put(1,1,bg(160)+pale+' UMDOOM '+bg(235)+amber+' //  ASH RELAY    '+grey+'SECTOR 07   /   '+ice+'RECOVER A + B    '+amber+'KILL GUARD > EXIT  '+reset)
# sky, ring planet and floor
for angle in range(4):test(dr,angle,'sky'+str(angle))
for angle in range(4):
  L('sky'+str(angle))
  for y in range(10):
    if y<10:
        s=''
        for x in range(78):
            r=math.hypot((x-(43 if angle==0 else 100))/2,y-6)
            m=7+math.sin(x*.32+angle*7)*1.4+math.sin(x*.75)*.7
            val='.' if (x*37+y*83)%73==0 else ' '
            if r<4.4:val='@' if y<6 else '='
            if y>=m:val='^' if y<m+.6 else '#'
            if angle!=0 and 0<y and ((x+angle*17)%30<4 and y>1 or (x+angle*17)%30<9 and y>4):
                val='#' if y!=3 else '!'
            s+=val
        put(y+2,1,bg([232,233,234,235,52,52,88,88,124,160][y])+fg(215 if y<=6 else 233)+s)
  jump('ground')
L('ground')
for y in range(10,20):
        s=''
        for x in range(78):
            z=10/(y-9.5)
            a=(x-39)/40.6*z+.5
            val='.'
            if min(a%1,1-a%1)<.022:val='/' if x>39 else '\\'
            elif (x*7+y*11)%13>8:val=' '
            if z%1<.08:val='-'
            if y in [17,18] and abs(x-39) in range(9,14):val='/'
            s+=val
        put(y+2,1,bg(233)+fg(237+(y-10)//2)+s)
text(reset+bg(233))
call('walls',ret)
text(reset)
go(sret)
L('gun')
test(msg,3,'burst')
test(msg,11,'burst')
jump('aim')
L('burst')
for j,s in enumerate(['   .  *    .   ',r' *  \  |  /  + ',r'   - *#@#* -   ',r'+  /  ***  \  .','   *  .   *    ']):
    put(j+9,40-len(s)//2,(red if j%2==0 else amber)+s)
L('aim')
# reticle
test(target,0,'noLock')
put(12,37,red+'>');put(12,43,'<')
jump('armed')
L('noLock')
put(12,38,pale+'-');put(12,42,'-')
L('armed')
put(12,40,amber+'+')
test(shot,0,'steady')
for j,s in enumerate([r'\  |  /',r' ._\ | /_. ',r'--=*****=--',r"  '/ | \'  "]):
    put(13+j,40-len(s)//2,(amber if j%2 else pale)+s)
L('steady')
test(weapon,1,'scatter')
for j,s in enumerate(['_n_',r'/___'+chr(92),r'|+===+|',r'/|####|'+chr(92),r'__/|  []  |\__',r'/.::|______|::.\\',r'/:::/(______)\:::'+chr(92)]):
    put(15+j,40-len(s)//2,bg(232)+fg([250,251,81,247,242,245,239][j])+s)
jump('hud')
L('scatter')
for j,s in enumerate([r'__   __',r'/==\_/=='+chr(92),r'|###|#|###|',r'/|###|#|###|'+chr(92),r'/ [+=======+] '+chr(92),r'___/__|=========|__\___',r'/.:/   |=========|   \:.'+chr(92)]):
    put(15+j,40-len(s)//2,bg(232)+fg([214,250,247,244,215,240,246][j])+s)
L('hud')
def bar(y,c=235):put(y,1,bg(c)+' '*78)
test(damage,0,'undamaged')
for row in range(2,22):
    put(row,1,bg(160)+pale+'!')
    put(row,78,'!')
L('undamaged')
bar(22);bar(23)
put(22,2,grey+'INTEGRITY     WEAPON          SHELLS     CORES     KILLS     FACING')
put(23,2,red);num(hp);text('%')
put(23,16,amber)
test(weapon,1,'w2')
text('01 PULSE');jump('wend')
L('w2');text('02 SCATTER')
L('wend')
put(23,32,pale);num(ammo)
put(23,43,ice);num(keys);text('/2')
put(23,53,pale);num(kills);text('/'+str(len(enemies)))
for d,name in enumerate(['NORTH','EAST','SOUTH','WEST']):
    test(dr,d,'dir'+name)
for d,name in enumerate(['NORTH','EAST','SOUTH','WEST']):
    L('dir'+name);put(23,63,amber+name);jump('info')
L('info')
bar(24,234)
test(damage,1,'hitmsg')
msgs=['LINK ONLINE','WALL','TARGET HIT','UNIT DOWN','NO TARGET','CORE SECURED','FULL REPAIR  +4 SHELLS','LOCKED / GET BOTH CORES','NO SHELLS / SWITCH TO PULSE','BLOCKED BY HOSTILE','WEAPON CHANGED','GUARD OFFLINE','WALK TO GREEN EXIT','DESTROY THE GUARD']
for j,s in enumerate(msgs):test(msg,j,'msg'+str(j))
L('hitmsg');put(24,2,red+'!! IMPACT   -10 HP');jump('danger')
for j,s in enumerate(msgs):
    L('msg'+str(j));put(24,2,(amber if j in [1,7,8,9,13] else ice)+s);jump('danger')
L('danger')
test(target,0,'nolock')
put(24,33,amber+'LOCK')
for p in enemies:
    test(target,var[p],'lock'+str(p))
for p in enemies:
    L('lock'+str(p))
    text(' GUARD ' if p==boss else ' DRONE ');num(var[p]);text(' HP')
    jump('nolock')
L('nolock')
test(attacker,0,'controls')
put(24,54,red+'! FIRE FROM ')
for d,name in enumerate(['N','E','S','W']):
    test(aux,d,'threat'+name)
for d,name in enumerate(['N','E','S','W']):
    L('threat'+name);text(name+' IN ');num(cool);jump('controls')
L('controls')
text(reset)
put(25,1,grey+'-'*78)
put(26,2,amber+'8/2 '+pale+'MOVE    '+amber+'4/6 '+pale+'TURN    '+amber+'7/9 '+pale+'STRAFE    '+amber+'5 '+pale+'FIRE    '+amber+'1 '+pale+'SWAP    '+amber+'3 '+pale+'MAP    '+amber+'0 '+pale+'QUIT')
put(27,2,grey+'PULSE  1 DMG / INF     SCATTER  3 DMG / 1 SHELL     GREEN +  REPAIR & AMMO'+reset)
L('input')
put(28,2,red+'> '+reset)
prompt()
for j,s in enumerate(['end','swap','back','map','left','fire','right','slideL','forward','slideR']):test(cmd,j,s)
jump('input')

L('map')
text(reset+clear)
put(2,5,red+'UMDOOM'+pale+'  /  '+amber+'TACTICAL MAP')
for y,row in enumerate(M):
    put(y+4,5,grey+''.join('##' if c=='#' else '  ' for c in row))
for p in objs:
    test(var[p],0,'gone'+str(p))
    t=tile(p)
    put(p//W+4,p%W*2+5,{'A':ice,'B':amber,'G':fg(213),'T':red,'E':fg(82),'H':fg(118)}[t]+('+' if t=='H' else t)+' ')
    L('gone'+str(p))
for p in cells:test(pos,p,'here'+str(p))
for p in cells:
    L('here'+str(p));put(p//W+4,p%W*2+5,'');jump('pointer')
L('pointer')
for d in range(4):test(dr,d,'pointer'+str(d))
for d in range(4):
    L('pointer'+str(d));text(bg(15)+fg(16)+'^>v<'[d]+' '+reset);jump('legend')
L('legend')
for j,s in enumerate(['A / B    POWER CORES','T        DRONE','G        GUARD','+        REPAIR + SHELLS','E        EXIT','^        YOU / FACING']):
    put(5+2*j,42,[ice,red,fg(213),fg(118),fg(82),pale][j]+s)
put(21,5,amber+'3  RETURN TO GAME     '+grey+'MAP PAUSES COMBAT'+reset)
prompt()
test(cmd,0,'end')
jump('frame')
# map return: recreate sprite list by jumping to previously stored sret.
def clearshot():setv(shot,0);setv(msg,0)
L('swap')
clearshot();setv(msg,10)
test(weapon,1,'single');setv(weapon,1);jump('scan')
L('single');setv(weapon,0);jump('scan')
for name,step in [('left',-1),('right',1)]:
    L(name);clearshot();setv(dr,v(dr,step));assign(dr,-1,dr,3);assign(dr,4,dr,0);jump('scan')
for name,off in [('forward',0),('back',2),('slideL',3),('slideR',1)]:
    L(name);clearshot()
    for d in range(4):test(dr,d,'move'+str((d+off)%4))
for d in range(4):
    L('move'+str(d));query(dirs[d],'wall','pass'+str(d))
    L('pass'+str(d));setv(tmp,v(pos,dirs[d]));jump('check')
L('wall');setv(msg,1);jump('scan')
L('check')
for p in objs:test(tmp,p,'step'+str(p))
L('walk');setv(pos,v(tmp));jump('scan')
for p in objs:
    L('step'+str(p))
    test(var[p],0,'walk')
    t=tile(p)
    if t in 'GT':
        setv(msg,9);jump('scan')
    elif t in 'AB':
        setv(keys,v(keys,1));setv(var[p],0);setv(msg,5);jump('walk')
    elif t=='H':
        setv(hp,100);setv(ammo,v(ammo,4));setv(msg,6);setv(var[p],0);jump('walk')
    else:
        test(keys,2,'unlock');setv(msg,7);jump('scan')
        L('unlock');test(var[boss],0,'win');setv(msg,13);jump('scan')
L('fire')
setv(shot,1);test(weapon,0,'shoot');test(ammo,0,'empty');setv(ammo,v(ammo,-1))
L('shoot')
for p in enemies:test(target,var[p],'shoot'+str(p))
setv(msg,4);jump('scan')
L('empty');setv(shot,0);setv(msg,8);jump('scan')
for p in enemies:
    i=var[p];s='kill'+str(p)
    L('shoot'+str(p));setv(msg,2)
    for _ in range(3):
        setv(i,v(i,-1));test(i,0,s)
        if _==0:test(weapon,0,'scan')
    jump('scan')
    L(s);setv(kills,v(kills,1));setv(msg,11 if p==boss else 3)
    jump('scan')
for name,color,title,sub in [('win',ice,'RELAY ONLINE','BOTH CORES EXTRACTED   /   GUARD DESTROYED'),('dead',red,'SIGNAL LOST','SUIT INTEGRITY DEPLETED')]:
    L(name);text(reset+clear)
    put(7,17,color+'='*46)
    put(9,17,pale+title.center(46))
    put(11,17,color+sub.center(46))
    put(13,17,color+'='*46)
    put(15,27,amber+'UNITS DESTROYED   ');num(kills);text('/'+str(len(enemies)))
    if name=='win':
        test(kills,len(enemies),'perfect')
        jump('finish')
        L('perfect')
        put(16,27,ice+'SECTOR FULLY CLEARED')
        L('finish')
    put(18,27,pale+'5 RESTART    0 EXIT'+reset)
    prompt();test(cmd,5,'start');jump('end')
L('end')
text(reset+clear)
emit('이 사람이름이냐ㅋㅋ')
print('raw',len(lines),len(labels))
# Relocation: pad branch targets to easily factorable Um numbers.
limit=180000
enc={}
def add(n,s):
    if 0<n<=limit and (n not in enc or len(s.encode())<len(enc[n].encode())):enc[n]=s
for n in range(1,1100):
    z=ch(n)
    if len(z.encode())<54:add(n,z)
for i in range(1,1100):
    if i not in enc:continue
    for j in range(2,min(i,limit//i)+1):
        if j in enc:add(i*j,enc[i]+' '+enc[j])
print('packed',len(enc))
packed=[]
addresses={}
wanted=set(labels.values())
for j,s in enumerate(lines,1):
    if j in wanted:
        while len(packed)+1 not in enc:
            packed.append('')
            assert len(packed)<limit
        addresses[j]=enc[len(packed)+1]
    packed.append(s)
for j,s in enumerate(packed):
    if '@' in s:
        a,b=s.split('@')
        packed[j]=a+addresses[labels[b]]
print('packed lines',len(packed))
(out/'UMDOOM.umm').write_bytes(('\n'.join(packed)+'\n').encode())



