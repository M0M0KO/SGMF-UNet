from pathlib import Path
import json,argparse
import numpy as np
import nibabel as nib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

def components(mask):
    labels=np.zeros(mask.shape,np.int32);n=0
    shape=mask.shape
    for xyz in np.argwhere(mask):
        x,y,z=map(int,xyz)
        if labels[x,y,z]:continue
        n+=1;labels[x,y,z]=n;stack=[(x,y,z)]
        while stack:
            a,b,c=stack.pop()
            for aa,bb,cc in [(a-1,b,c),(a+1,b,c),(a,b-1,c),(a,b+1,c),(a,b,c-1),(a,b,c+1)]:
                if 0<=aa<shape[0] and 0<=bb<shape[1] and 0<=cc<shape[2] and mask[aa,bb,cc] and labels[aa,bb,cc]==0:
                    labels[aa,bb,cc]=n;stack.append((aa,bb,cc))
    return labels,n
def main():
    parser = argparse.ArgumentParser(description="Draw Figure 3 from authorised cases and archived component measurements.")
    for field in ("cases", "evidence", "provenance", "output"):
        parser.add_argument("--" + field, type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.suffix.lower() != ".png":
        parser.error("Choose a new private PNG path.")
    local = args.cases.resolve()
    old = json.loads(args.provenance.read_text(encoding="utf-8"))
    data = json.loads(args.evidence.read_text(encoding="utf-8"))
    examples=data['component_examples_available']
    hit=max([r for r in examples if r['sgmf_detected'] and r['volume_ml']<.5],key=lambda r:r['volume_ml'])
    miss=max([r for r in examples if r['all_missed']],key=lambda r:r['volume_ml'])

    for record in (hit, miss):
        if (local / record['subject']).resolve().parent != local:
            raise ValueError("Expected one local case directory per subject")
    if hit['subject']==miss['subject']:
        raise ValueError("The selected illustrations must come from distinct cases")
    panel_specs=[(hit['subject'],None,'a  Near-median example'),
                 (miss['subject'],None,'b  Low-Dice example'),
                 (hit['subject'],hit,f"c  Detected reference component ({hit['volume_ml']:.3f} mL)"),
                 (miss['subject'],miss,f"d  Reference component missed by all four models ({miss['volume_ml']:.3f} mL)")]
    models=['sgmf_unet','monai_unet','segresnet','swinunetr']
    plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Helvetica','DejaVu Sans'],'font.size':7,'pdf.fonttype':42,'svg.fonttype':'none'})
    fig,axes=plt.subplots(4,6,figsize=(7.2,7.5));fig.subplots_adjust(left=.035,right=.985,top=.92,bottom=.045,wspace=.09,hspace=.63)
    headers=['DWI','Reference','SGMF-UNet','MONAI 3D U-Net','SegResNet','SwinUNETR']
    for row,(subject,comp,label) in enumerate(panel_specs):
        root=local/subject;gt=nib.as_closest_canonical(nib.load(root/'label.nii.gz'));mask=np.asarray(gt.dataobj)>0
        dwi=nib.as_closest_canonical(nib.load(root/'dwi.nii.gz'));v=np.asarray(dwi.dataobj,dtype=float);lo,hi=np.percentile(v[np.isfinite(v)&(v!=0)],[1,99]);gray=np.clip((v-lo)/(hi-lo),0,1)
        selected=mask
        if comp:
            lab,_=components(mask);selected=lab==comp['component'];z=comp['slice'];coords=np.argwhere(selected[:,:,z]);cx,cy=np.mean(coords,axis=0)
            x0=max(0,int(cx)-13);x1=min(mask.shape[0],x0+26);y0=max(0,int(cy)-13);y1=min(mask.shape[1],y0+26)
        else:z=int(mask.sum(axis=(0,1)).argmax());x0,y0=0,0;x1,y1=mask.shape[:2]
        plane=lambda a:np.flip(a[x0:x1,y0:y1,z].T,(0,1))
        ref=plane(selected);background=plane(gray)
        for col,ax in enumerate(axes[row]):
            ax.set_gid(f'r{row}c{col}');ax.imshow(background,cmap='gray',vmin=0,vmax=1,interpolation='nearest')
            if col:
                if col==1:overlay=ref;color='#E64B35'
                else:
                    pred=nib.as_closest_canonical(nib.load(root/(models[col-2]+'_prediction.nii.gz')));overlay=plane(np.asarray(pred.dataobj)>0);color='#0072B2'
                rgba=np.zeros((*ref.shape,4));rgba[...,:3]=matplotlib.colors.to_rgb(color);rgba[...,3]=overlay*.48;ax.imshow(rgba,interpolation='nearest')
                if col>1:ax.contour(ref.astype(float),levels=[.5],colors=['#E64B35'],linewidths=.55)
            if row==0:ax.set_title(headers[col],fontsize=6.5,pad=6)
            if col>=2:
                if comp:stat=f"Max IoU {comp['max_iou'][models[col-2]]:.3f}"
                else:stat=f"3D Dice {next(c for c in old['cases'] if c['subject_id']==subject)['models'][models[col-2]]['archived_dice_3d']:.3f}"
                ax.text(.5,-.06,stat,transform=ax.transAxes,ha='center',va='top',fontsize=6.5)
            if col==0:
                length_mm=10 if comp else 20;sp=float(np.linalg.norm(gt.affine[:3,0]));length=length_mm/sp
                start=3 if comp else 13
                ax.plot([start,start+length],[ref.shape[0]-4]*2,color='white',lw=1.2)
                ax.text(start+length/2,ref.shape[0]-6,f'{length_mm} mm',color='white',ha='center',va='bottom',fontsize=5.5)
            ax.set_axis_off()
        fig.canvas.draw();pos=axes[row,0].get_position();fig.text(.035,pos.y1+(.057 if row==0 else .026),label,fontsize=8,weight='bold',va='bottom')
    fig.legend(handles=[Line2D([0],[0],color='#E64B35',lw=.9,label='Reference outline'),Patch(facecolor='#0072B2',alpha=.5,label='Prediction')],loc='lower center',ncol=2,fontsize=7,frameon=False,bbox_to_anchor=(.5,0))

    with args.output.open("xb") as stream:
        fig.savefig(stream, format="png", dpi=600)
    plt.close(fig)


if __name__ == "__main__":
    main()
