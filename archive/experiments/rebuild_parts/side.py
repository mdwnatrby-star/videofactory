from rb import *
def patched(polys_srcs):
    im=SHEET.copy()
    for poly,box in polys_srcs:
        x0,y0,x1,y1=box; tile=SHEET.crop(box); tw,th=tile.size
        xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
        bx0,by0,bx1,by1=int(min(xs))-6,int(min(ys))-6,int(max(xs))+7,int(max(ys))+7
        big=Image.new('RGB',(bx1-bx0,by1-by0))
        for yy in range(0,big.height,th*2):
            for xx in range(0,big.width,tw):
                big.paste(tile,(xx,yy)); 
                big.paste(tile.transpose(Image.FLIP_TOP_BOTTOM),(xx,yy+th)) if yy+th<big.height else None
        m=poly_mask(big.size,[(x-bx0,y-by0) for x,y in poly],feather=1.5)
        im.paste(big,(bx0,by0),m)
    return im
HEAD=[(768,28),(800,24),(850,30),(874,50),(878,62),(870,80),(872,100),(868,122),(862,150),(848,160),(832,146),(818,122),(808,106),(796,102),(782,104),(768,96),(768,80)]
ARM=[(774,196),(796,205),(812,232),(824,262),(834,292),(836,322),(830,346),(814,352),(800,338),(790,322),(782,300),(770,288),(766,262),(768,226)]
NEAR=[(765,436),(815,436),(815,462),(822,462),(826,470),(836,485),(848,492),(852,500),(850,505),(775,507),(766,500),(768,470),(765,460)]
FILL=patched([(HEAD,(796,360,836,420)),(ARM,(796,360,836,420))])
def build_side():
    body_poly=[(776,98),(800,96),(830,110),(842,140),(856,170),(868,200),(873,260),(875,330),(874,400),(876,433),(850,441),(790,443),(750,437),(738,431),(736,380),(742,300),(748,230),(756,170),(768,125)]
    P={}
    P['body']=Part('body',body_poly,(805,300),src=FILL)
    P['legF']=Part('legF',NEAR,(790,437),tint=0.8)
    P['legN']=Part('legN',NEAR,(790,437))
    P['head']=Part('head',HEAD,(812,108),parent=P['body'])
    P['arm']=Part('arm',ARM,(796,175),parent=P['body'])
    # cane: separate
    cane=[(868,296),(880,288),(896,290),(908,296),(913,308),(906,314),(900,306),(890,303),(884,312),(880,360),(874,440),(868,505),(860,506),(866,430),(872,350),(872,310)]
    P['cane']=Part('cane',cane,(878,300))
    order=['legF','body','legN','arm','head','cane']
    return P,order
if __name__=='__main__':
    P,order=build_side()
    bg=Image.new('RGB',(1280,853),(255,0,255))
    from rb import render
    V=np.array([[1,0,0],[0,1,0],[0,0,1]],float)
    # raw layout test: offset legF to show
    P['legF'].tx=0
    im=render([P[k] for k in order],V,(1280,853),bg)
    im.crop((700,10,950,520)).resize((500,1020)).save('side_rest.png')
    # parts on magenta separately
    for k in ['head','arm','legN','cane']:
        p=P[k]; im=Image.new('RGB',p.img.size,(255,0,255)); im.paste(p.img,(0,0),p.img); im.save(f'part_{k}.png')
