import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import MaxNLocator
import json,csv,numpy as np
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9.3,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8097a6','axes.labelcolor':'#19384d','xtick.color':'#19384d','ytick.color':'#19384d','text.color':'#19384d','axes.axisbelow':True,'axes.grid':False,'xtick.major.size':0,'ytick.major.size':0})
navy='#173752'; teal='#00766c';gold='#BD781B';blue='#497AA8';purple='#6F6195'
def save(n):
 plt.savefig(f'results/fig{n}.png',facecolor='white',dpi=430,pad_inches=.02,bbox_inches='tight');plt.close()
a=json.load(open('results/release_validation.json'))['cases']
fig,ax=plt.subplots(figsize=(7.1,1.54));ax.set(xlim=(0,4),ylim=(0,1));ax.axis('off')
for i,(title,t1,t2) in enumerate([('Specify','Demand and shares','Roles and bounds'),('Construct','Stocks and costs','Symbolic payoffs'),('Solve','Follower responses','Leader choice'),('Check','Feasible directions','Rank or exclude')]):
 x=i+.43
 ax.add_patch(Rectangle((i+.005,.26),.86,.66,fc='#eff4f7',ec='none'))
 ax.add_patch(Rectangle((i+.005,.895),.86,.035,fc=teal if i>1 else navy,ec='none'))
 ax.text(x,.762,title,fontsize=10.5,weight='bold',ha='center',va='center',color=teal if i>1 else navy)
 ax.text(x,.48,t1+'\n'+t2,size=8.25,ha='center',va='center',linespacing=1.44)
 if i<3:ax.annotate('',(i+1.007,.60),(i+.864,.60),arrowprops={'arrowstyle':'-|>','color':navy,'lw':1.4,'shrinkA':0,'shrinkB':0})
ax.plot([.43,.43,3.43,3.43],[.24,.11,.11,.24],c=teal,lw=1.1)
ax.text(1.95,.11,'  Repeat across parameter values and record each verdict  ',size=8.8,weight='bold',color=teal,ha='center',va='center',bbox=dict(fc='white',ec='none',pad=1))
save(1)
fig,ax=plt.subplots(figsize=(7.0,1.77));labs=['RF','RL','DF','DL'];x=np.arange(3)
for j,(n,c) in enumerate(zip(labs,[blue,teal,navy,gold])):
 v=np.array([r['solutions'][n]['payoffs']['x'] for r in a[1:]])*1000
 bars=ax.bar(x+(j-1.5)*.19,v,width=.168,color=c,label=n)
 ax.bar_label(bars,fmt='%.2f',padding=2,fontsize=7.65)
ax.set_xticks(x,['Stock and cost','Signal ceiling','Readiness lag']);ax.grid(axis='y',c='#dde5eb');ax.set_ylim(0,35);ax.set_ylabel('Focal payoff (×10⁻³)');ax.legend(loc='upper center',bbox_to_anchor=(.5,1.26),ncol=4,frameon=False,fontsize=8.8)
save(2)
fig,ax=plt.subplots(figsize=(7.1,1.14));ax.axis('off');ax.set(xlim=(-1.48,6),ylim=(-.14,4.93))
data=list(csv.DictReader(open('results/claims.csv')))
for j,t in enumerate(['RL > RF','DF > DL','RL > DF','e interior','d interior','Feasible']):ax.text(j+.5,4.32,t,weight='bold',ha='center',va='center',size=8.5)
for i,lab in enumerate(['Baseline','Stock and cost','Signal ceiling','Readiness lag']):
 ax.text(-.08,3.5-i,lab,va='center',ha='right',size=8.65)
 for j in range(6):
  r=next(r for r in data if r['axis']=='17' and r['case']==a[i]['label'] and r['claim']=='C'+str(j+1))
  k=next(k for k in ['passed','failed','skipped'] if r[k]=='289')
  fc,t={'passed':(teal,'Pass'),'failed':('#f7dfab','Fail'),'skipped':('#e2e9ee','Skip')}[k]
  ax.add_patch(Rectangle((j+.008,3-i+.035),.984,.93,color=fc,lw=0))
  ax.text(j+.5,3.5-i,t,va='center',ha='center',color='white' if k=='passed' else navy,fontsize=8.45,weight='bold')
save(3)
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.0,2.12),gridspec_kw=dict(width_ratios=[1.33,1],wspace=.37))
e=np.linspace(0,1,1001);A=lambda t:1/(1+np.exp(-8*(t-.5)));H=lambda t:np.logaddexp(0,8*(t-.5))/8
k=.06410275305857684;v=(H(1)-H(e)-(1-e)*A(e))/(4*(1+np.exp(1.2*(A(e)-A(0)))))-k*(1-e)
ax.plot(e,1000*v,color=navy,lw=1.9);ax.set_ylim(-21.5,2.5);ax.axhline(0,lw=.8,c='#798c99',ls='--')
for x,col,lab,dx in [(.163613,teal,'Interior',-.06),(1,gold,'Terminal',-.28)]:
 ax.scatter([x],[0],s=36,c=col,zorder=4)
 ax.annotate(lab,xy=(x,0),xytext=(x+dx,-6.5),arrowprops=dict(arrowstyle='-',color=col),color=col,fontsize=8.75,weight='bold')
ax.set_xlabel('Entry time');ax.set_ylabel('Follower payoff (×10⁻³)');ax.set_title('A   Follower choice',loc='left',weight='bold',size=10)
y=[.002785983430479578,.05640069445090029];bars=bx.bar([0,1],np.array(y)*1000,width=.56,color=[teal,gold]);bx.set_xticks([0,1],['Interior','Terminal']);bx.bar_label(bars,fmt='%.3f',padding=2,size=8.8);bx.set_ylim(0,68);bx.set_xlim(-.65,1.65);bx.set_ylabel('Pioneer payoff (×10⁻³)');bx.set_title('B   Pioneer outcome',loc='left',weight='bold',size=10)
for ax in [ax,bx]:ax.grid(axis='y',c='#e1e8eb')
save(4)

# Phase diagram for the silent follower. Upper boundary computed independently.
from matplotlib.colors import ListedColormap
from phase import boundary, branch
from scipy.optimize import brentq
rows=list(csv.DictReader(open('results/phase.csv')))
bound=list(csv.DictReader(open('results/boundaries.csv')))
assert len(rows)==17141 and len(bound)==61
b=np.array([float(x['beta']) for x in bound])
kc=np.array([float(x['terminal_cost']) for x in bound])
ki=np.array([float(x['initial_cost']) for x in bound])
beta0=brentq(lambda z:boundary(z)[1]-.064,.6,2.4)
print('Switch at cost 0.064:',beta0)
Z=np.array([{'early':0,'interior':1,'terminal':2}[branch(float(r['e81']))] for r in rows]).reshape(61,281).T
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.45,2.84),gridspec_kw=dict(wspace=.32))
ax.imshow(Z,extent=(.275,3.325,-.000125,.070125),interpolation='nearest',origin='lower',aspect='auto',
          cmap=ListedColormap(['#d7e7f4','#b1e1d5','#ffe2a3']),vmin=0,vmax=2)
ax.plot(b,kc,color='#975301',lw=1.5)
ax.plot(b,ki,color=navy,lw=1.3,ls='--')
ax.text(1.82,.010,'Immediate',fontsize=9.2,weight='bold',ha='center')
ax.text(1.82,.046,'Interior',fontsize=9.2,weight='bold',ha='center')
ax.text(2.21,.0662,'Terminal',fontsize=8.45,weight='bold',ha='center')
ax.set_ylim(0,.07)
ax.set_ylabel('Early-deployment cost')
ax.set_title('A   Entry regimes',loc='left',size=10.2,weight='bold')
bx.fill_between(b,kc,.0666,color='#ffe2a3')
bx.fill_between(b,.0618,kc,color='#b1e1d5')
bx.plot(b,kc,lw=1.6,c='#975301')
bx.axhline(.064,color=navy,ls='--',lw=1.1)
bx.scatter([beta0],[.064],c=navy,s=25,zorder=5)
bx.annotate(f'β ≈ {beta0:.3f}',xy=(beta0,.064),xytext=(.48,.06273),
            arrowprops=dict(arrowstyle='-',color=navy),size=9.1,weight='bold')
bx.text(2.5,.0654,'Terminal',ha='center',weight='bold',fontsize=9.1)
bx.text(1.52,.06214,'Interior',ha='center',weight='bold',fontsize=9.1)
bx.set_ylim(.0618,.0666)
bx.set_yticks(np.arange(.062,.067,.001))
bx.set_title('B   Terminal threshold',loc='left',size=10.2,weight='bold')
for ax in (ax,bx):
    ax.set_xlim(.30,3.30)
    ax.set_xticks([.3,.9,1.5,2.1,2.7,3.3])
    ax.set_xlabel('Installed-base sensitivity β')
    ax.tick_params(axis='both',labelsize=8.4)
save(5)

# Distance to the nearest sample, measured independently of local refinement
raw=list(csv.DictReader(open('results/peak_release.csv')))
base=[r for r in raw if r['series']=='original21' and r['intervals']=='81']
assert len(base)==21
distance=np.array([float(r['grid_distance'])*1000 for r in base])
success=np.array([r['hit']=='1' for r in base])
limit=1000*np.sqrt((1.1-float(base[0]['grid_broad']))/10000)
fig,ax=plt.subplots(figsize=(7.0,1.68))
ax.axhspan(0,limit,color='#e2f3ef')
ax.axhline(limit,ls='--',color=navy,lw=1.)
xs=np.arange(21)
ax.scatter(xs[success],distance[success],s=28,color=teal,label='Release hit')
ax.scatter(xs[~success],distance[~success],s=33,color=gold,marker='x',label='Release miss')
ax.set(xlim=(-.65,20.65),ylim=(0,6.55),xticks=range(0,21,2),yticks=[0,2,4,6])
ax.set_xlabel('Peak position index j')
ax.set_ylabel('Grid distance (×10⁻³)')
ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.00),ncol=2,fontsize=8.6)
save(6)
