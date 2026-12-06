import sys, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
OUT=sys.argv[1]
BLUE, ORANGE, GREY, TXT, TXT2 = '#257de0', '#f47230', '#b8b8b8', '#191919', '#666666'
plt.rcParams.update({'font.family':'DejaVu Sans','figure.dpi':150})
fig=plt.figure(figsize=(9,5.6)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,62); ax.axis('off')
fig.text(0.06,0.965,'Where a ZIP code\'s inactivity number comes from',fontsize=15,fontweight='bold',color=TXT,va='top')
fig.text(0.06,0.905,'PLACES runs each ZIP code\'s mix of residents through a national survey model, then adjusts for its\ncounty and state. Nothing about its streets goes in.',fontsize=10.5,color=TXT2,va='top')
def box(x,y,w,h,title,body,ec,fc='white',ls='-',tc=TXT):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',ec=ec,fc=fc,lw=1.6,ls=ls))
    ax.text(x+1.2,y+h-1.3,title,fontsize=10.5,fontweight='bold',color=tc,va='top')
    ax.text(x+1.2,y+h-4.6,body,fontsize=9.1,color=TXT2 if tc==TXT else tc,va='top',linespacing=1.35)
def arrow(x0,y0,x1,y1,c=TXT2,ls='-'):
    ax.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=13,color=c,lw=1.4,ls=ls))
box(5,35,30,10,'Who lives in the ZIP code','Age, sex, race/ethnicity, education:\nfitted on BRFSS survey answers,\napplied to the ZIP code\'s residents',BLUE)
box(5,21,30,10,'County % below 150% FPL','Share of adults below 150% of the\nfederal poverty level (ACS); one\nvalue for every ZIP code in the county',BLUE)
box(5,7,30,10,'County and state adjustments','The only parts estimated from\nsurvey answers about each place',ORANGE)
box(44,21,20,10,'PLACES model','Fitted once,\nnationally',TXT2,fc='#f5f5f5')
box(73,21,22,10,'ZIP code estimate','e.g. 26.9% of adults\ninactive',TXT)
for y in (40,26,12): arrow(36,y,43.5,26 if y==26 else (28.5 if y==40 else 23.5))
arrow(65,26,72.5,26)
box(44,40,50,9.5,'✕  Walkability, streets, sidewalks, transit','Not an input. Streets can reach the estimate only\nthrough who lives there.',GREY,ls=(0,(4,3)),tc='#9a9a9a')
ax.text(73,16.5,'Two ZIP codes in one county with\nthe same mix of residents get the\nsame number, however different\ntheir streets.',fontsize=9.3,color=TXT,va='top',linespacing=1.35)
fig.text(0.06,0.02,'Simplified from the CDC PLACES method (multilevel regression and poststratification of BRFSS survey responses);\ninputs as listed at cdc.gov/places/methodology. The example value is illustrative.',fontsize=8.5,color=TXT2)
fig.savefig(f'{OUT}/2_how_the_number_is_made.png'); plt.close(fig)
