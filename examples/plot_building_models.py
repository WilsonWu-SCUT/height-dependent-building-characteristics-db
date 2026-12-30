"""Reproduce assets/building-models.png from the public PNGs; requires Matplotlib."""
import json
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from seismic_database import Database

def main():
    models={r['model_id']:r for r in Database(ROOT/'data/buildings.sqlite3').models()}
    ids=json.loads((ROOT/'examples/data/illustrations.json').read_text('utf8'))['model_ids']
    groups=[('Residential',[m for m in ids if models[m]['occupancy']=='residential'],.545,.885),
            ('Office',[m for m in ids if models[m]['occupancy']=='office'],.115,.455)]
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#143237','savefig.facecolor':'white'})
    fig=plt.figure(figsize=(10.8,7.8),facecolor='white')
    fig.text(.04,.96,'Building illustrations',fontsize=22,weight='bold')
    for label,selected,baseline,heading_y in groups:
        fig.text(.04,heading_y,label,fontsize=14,weight='bold')
        for i,mid in enumerate(selected):
            m=models[mid];center=.16+i*.225
            pixels=plt.imread(ROOT/'data/images'/(mid+'.png'))
            ys,xs=np.nonzero(np.min(pixels[:,:,:3],axis=2)<.97)
            left=max(0,int(xs.min())-12);right=min(pixels.shape[1],int(xs.max())+13)
            top=max(0,int(ys.min())-12);bottom=min(pixels.shape[0],int(ys.max())+13)
            aspect=(right-left)/(bottom-top)
            height=min(.31,.205*10.8/7.8/aspect)
            width=height*7.8/10.8*aspect
            ax=fig.add_axes([center-width/2,baseline,width,height])
            ax.imshow(pixels);ax.set_xlim(left,right);ax.set_ylim(bottom,top);ax.axis('off')
            fig.text(center,baseline-.022,mid,ha='center',fontsize=10.5,weight='bold')
            fig.text(center,baseline-.049,'H = %g m | %s storeys' % (float(m['building_height_m']),m['storeys']),ha='center',fontsize=8.5,color='#62777a')
    colors=['#14838a','#e6bc58','#b0d99c','#5ab1a3','#91b1ad']
    labels=['Beams','Columns','Walls','Coupling beams','Braces']
    fig.legend(handles=[Patch(facecolor=c,label=l) for c,l in zip(colors,labels)],loc='lower center',bbox_to_anchor=(.5,.023),ncol=5,frameon=False,fontsize=8.5)
    out=ROOT/'assets/building-models.png';fig.savefig(out,dpi=200);plt.close(fig);print(out.name)

if __name__=='__main__':main()
