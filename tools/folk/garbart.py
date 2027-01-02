# the cloth of the tailored clothes, drawn flat: seams, folds, buttons, pockets; grey, dyed on the page
LAY.update(suit=(6,23,9,9),coat=(15,25,9,7),front=(29.2,19.3,2.7,5.0),swt=(24,25,8,7),rib=(10.1,17.1,5.7,1.8))
def sheet(cell,rows_top,kind):
    x,y,w,h=LAY[cell]; S=2; W,H=int(w*Q*S),int(h*Q*S); k=Q*S; base=.81; im=Image.new('F',(W,H),base); d=ImageDraw.Draw(im); sh=Image.new('F',(W,H),0.); e=ImageDraw.Draw(sh)
    F=lambda z,y_,b=0: (((z+.17)/.12+(2.9 if b else 0))*k,((rows_top-y_)/.12)*k); SL=lambda a,z: ((5.85+(a/np.pi*.5+.5)*2.3)*k,((z-.10)/.12)*k)
    ln=lambda pts,c=.36,wd=.0030: d.line(pts,fill=c,width=max(1,int(wd/.12*k)),joint='curve'); soft=lambda pts,a=.12,wd=.012: e.line(pts,fill=a,width=int(wd/.12*k),joint='curve')
    cur=lambda f,n=24: [f(t) for t in np.linspace(0,1,n)]
    hem=.795 if kind=='suit' else .59; bt=1.083 if kind=='suit' else 1.07
    # front edge: left over right, rounded at the hem
    ln([F(.006,bt+.01),F(.006,hem-.01)])
    B=[1.060,.965] if kind=='suit' else [1.05,.93,.81,.70]
    for by in B: cx,cy=F(-.012,by); r=.0085/.12*k; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=.30); d.ellipse([cx-r*.62,cy-r*.75,cx+r*.55,cy+r*.45],fill=.52)
    for s in(-1,1): # pockets, darts, side seams
        py=.905 if kind=='suit' else .83; q=[F(s*.052,py),F(s*.118,py+.008),F(s*.119,py-.028),F(s*.053,py-.036),F(s*.052,py)]; d.polygon(q[:-1],fill=.78); ln(q,.42,.0022); soft([F(s*.052,py-.04),F(s*.118,py-.032)],.10,.008)
        ln(cur(lambda t:F(s*(.074+.006*np.sin(t*3)),1.16-.24*t)),.60,.0016)
        soft(cur(lambda t:F(s*(.105-.05*t),1.20-.13*t)),.09,.012); soft(cur(lambda t:F(s*(.02+.075*t),1.055+.05*t)),.10,.009); soft(cur(lambda t:F(s*(.018+.06*t),1.045-.035*t)),.08,.010)
    P_=[(.004,1.083),(.066,1.205),(.083,1.300),(.058,1.312),(.060,1.345),(.040,1.375)] if kind=='suit' else [(.004,1.07),(.075,1.200),(.095,1.305),(.066,1.318),(.068,1.350),(.045,1.378)]
    for s in(-1,1): d.polygon([F(s*z,y_) for z,y_ in P_]+[F(s*.02,1.38),F(0,1.08)],fill=.855); ln([F(s*z,y_) for z,y_ in P_],.33,.0034); ln([F(s*P_[2][0],P_[2][1]),F(s*.052,P_[3][1]-.004)],.33,.0030)
    ln([F(0,1.38,1),F(0,hem-.01,1)],.50,.0020); soft([F(0,.99,1),F(0,hem,1)],.10,.010)
    for s in(-1,1): ln(cur(lambda t:F(s*(.10-.035*np.sin(t*2)),1.27-.5*t,1)),.60,.0016); soft(cur(lambda t:F(s*(.03+.08*t),1.05+.07*t*t,1)),.10,.012); soft(cur(lambda t:F(s*(.13-.07*t),1.24-.10*t,1)),.09,.012)
    if kind=='coat':
        for q in range(-3,4): soft(cur(lambda t:F(q*.042+.01*q*t,.80-.31*t)),.07,.012); soft(cur(lambda t:F(q*.042+.01*q*t,.80-.31*t,1)),.07,.012)
        for b in(0,1): d.rectangle([*F(-.17,1.005,b),*F(.17,.978,b)],fill=.74); ln([F(-.17,1.005,b),F(.17,1.005,b)],.42,.0022); ln([F(-.17,.978,b),F(.17,.978,b)],.42,.0022)
        q=[F(-.018,1.012),F(.018,1.012),F(.018,.971),F(-.018,.971),F(-.018,1.012)]; ln(q,.32,.004)
    # sleeves: a seam along the back, folds at the elbow, buttons at the cuff
    ln([SL(-2.4,.12),SL(-2.4,.56)],.58,.0016)
    for z_,a0,a1,b in((.300,-.9,1.2,.13),(.325,-1.4,.6,.14),(.350,-.6,1.5,.12),(.375,-1.5,.2,.09),(.170,-1.2,.4,.10),(.195,.2,1.6,.10),(.47,-1.,.5,.08),(.50,0.,1.5,.08)): soft(cur(lambda t:SL(a0+(a1-a0)*t,z_+.012*np.sin(t*3))),b,.009)
    ln([SL(-3.1,.532),SL(3.1,.532)],.50,.0018)
    for i in range(3): cx,cy=SL(-2.15,.545-.013*i-.005); r=.0045/.12*k; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=.34)
    a=np.asarray(im)-np.asarray(sh.filter(ImageFilter.GaussianBlur(S*3)) if 0 else Image.fromarray((np.clip(np.asarray(sh),0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(S*3.0))).astype(float)/255
    a=np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((W//S,H//S),Image.LANCZOS)).astype(float)/255; X0,Y0,_,_=cell_(cell); A[Y0:Y0+a.shape[0],X0:X0+a.shape[1],:3]=a[...,None]; A[Y0:Y0+a.shape[0],X0:X0+a.shape[1],3]=1
def cell_(k): x,y,w,h=LAY[k]; return int(round(x*Q)),int(round(y*Q)),int(w*Q),int(h*Q)
def front(): # the shirt that shows in the opening, with a tie
    X0,Y0,w,h=cell_('front'); S=3; W,H=w*S,h*S; F=lambda z,y: ((z+.09)/.18*W,(1.40-y)/.34*H); im=Image.new('RGB',(W,H),(248,249,253)); d=ImageDraw.Draw(im); c1,c2,c3=(38,58,104),(62,88,146),(24,36,70)
    for s in(-1,1): d.polygon([F(s*.09,1.40),F(s*.022,1.40),F(s*.030,1.10),F(s*.09,1.10)],fill=(226,230,243)); d.line([F(s*.022,1.38),F(s*.028,1.08)],fill=(196,203,224),width=S*2)
    d.polygon([F(-.011,1.285),F(.011,1.285),F(.021,1.120),F(0,1.062),F(-.021,1.120)],fill=c1)
    for i in range(8): y=1.27-i*.026; d.line([F(-.024,y-.012),F(.024,y+.012)],fill=c2,width=S*5)
    M=Image.new('L',(W,H),0); ImageDraw.Draw(M).polygon([F(-.011,1.285),F(.011,1.285),F(.021,1.120),F(0,1.062),F(-.021,1.120)],fill=255); bg=Image.new('RGB',(W,H),(248,249,253)); e=ImageDraw.Draw(bg)
    for s in(-1,1): e.polygon([F(s*.09,1.40),F(s*.026,1.40),F(s*.034,1.06),F(s*.09,1.06)],fill=(224,229,243))
    e.polygon([F(.013,1.27),F(.024,1.12),F(.004,1.055),F(-.018,1.10)],fill=(206,212,230)); bg.paste(im,(0,0),M); e=ImageDraw.Draw(bg); e.line([F(-.011,1.285),F(-.021,1.120),F(0,1.062),F(.021,1.120),F(.011,1.285)],fill=c3,width=S*2)
    a=np.asarray(bg.resize((w,h),Image.LANCZOS)).astype(float)/255; A[Y0:Y0+h,X0:X0+w,:3]=a; A[Y0:Y0+h,X0:X0+w,3]=1
def knit_(): # a sweater: ribbed hem, cuffs and collar, three cables down the front
    x,y,w,h=LAY['swt']; W,H=int(w*Q),int(h*Q); v,u=np.mgrid[0:H,0:W]/Q; a=np.full((H,W),.86); st=.5+.5*np.sin(u*2*np.pi*16); a-=.018*(st**2); a-=.010*(.5+.5*np.sin(v*2*np.pi*20+np.sin(u*2*np.pi*16)*1.6))
    rib=.5+.5*np.sin(u*2*np.pi*8.33); Y=1.385-v*.12; body=u<5.8
    def cable(c,wd=.17):
        nonlocal a
        d=u-c; m=(abs(d)<wd)&(v<4.3); p=v*2*np.pi/.62
        for s in(0,np.pi): q=d-np.sin(p+s)*.085; a=np.where(m,np.maximum(a-.30*np.exp(-((abs(q)-.075)/.022)**2)*(np.cos(p+s)>-.35),.55),a)
        for e in(-wd,wd): a-=.16*np.exp(-((d-e)/.018)**2)*(v<4.3)
    for c in(1.4167,.72,2.11): cable(c)
    hem=ss(.858,.850,Y)*body; a=a*(1-hem)+(.70+.17*rib)*hem; a-=.20*np.exp(-((Y-.854)/.0022)**2)*body
    sl=u>5.85; z=v*.12+.10; cu=ss(.488,.496,z)*sl; r2=.5+.5*np.sin(u*2*np.pi*9.33); a=a*(1-cu)+(.70+.17*r2)*cu; a-=.20*np.exp(-((z-.490)/.0022)**2)*sl
    co=(v>6.0); a=np.where(co,.70+.17*(.5+.5*np.sin(u*2*np.pi*8.33)),a)
    X0,Y0,_,_=cell_('swt'); A[Y0:Y0+H,X0:X0+W,:3]=np.clip(a,0,1)[...,None]; A[Y0:Y0+H,X0:X0+W,3]=1
knit_()
# nothing but plain skin where clothes hide the body
for k in('skinF','skinM'):
    X0,Y0,w,h=cell_(k); c=A[Y0:Y0+h,X0:X0+w,:3]; med=np.median(c.reshape(-1,3),0); bad=(c[...,0]-c[...,2]<.06)|(c.max(-1)<.45); bad=np.asarray(Image.fromarray((bad*255).astype('u1')).filter(ImageFilter.MaxFilter(31)))>0; c[bad]=med; A[Y0:Y0+h,X0:X0+w,:3]=c
sheet('suit',1.385,'suit'); sheet('coat',1.385,'coat'); front()

for k in('vest','shirt'): # the blue shade in the white shirt is too strong
    X0,Y0,w,h=cell_(k); c=A[Y0:Y0+h,X0:X0+w,:3]; m=(ss(.10,.30,c[...,2]-c[...,0])*ss(.38,.55,c[...,2]))[...,None]; A[Y0:Y0+h,X0:X0+w,:3]=c*(1-m)+(np.array([.80,.83,.93])+.06*c)*m

X0,Y0,w,h=cell_('rib'); v,u=np.mgrid[0:h,0:w]/Q; r=(.5+.5*np.sin(u*2*np.pi*7.69))[...,None] # ribs in white
A[Y0:Y0+h,X0:X0+w,:3]=np.array([.885,.88,.90])*(1-r)+np.array([.985,.98,.975])*r; A[Y0:Y0+h,X0:X0+w,3]=1
X0,Y0,w,h=cell_('neck'); c=A[Y0:Y0+h,X0:X0+w,:3]; l=c.max(-1,keepdims=True); A[Y0:Y0+h,X0:X0+w,:3]=np.clip(np.array([.80,.16,.24])*np.clip(l,.15,1)*1.02+np.maximum(0,l-.9)*.3,0,1) # the ribbon at the collar: red, like the band of the cap
