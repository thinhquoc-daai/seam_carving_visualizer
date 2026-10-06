"""Reference implementation for fixtures. Imports no application code."""
import math

def energy(width, height, rgba):
    result=[]
    for y in range(height):
        for x in range(width):
            pairs=[(y*width+(x-1)%width,y*width+(x+1)%width),
                   (((y-1)%height)*width+x,((y+1)%height)*width+x)]
            total=sum((rgba[4*b+c]-rgba[4*a+c])**2 for a,b in pairs for c in range(3))
            result.append(math.sqrt(total))
    return result

def orient(values,width,height,direction):
    if direction=='vertical':return list(values),width,height
    return [values[y*width+x] for x in range(width) for y in range(height)],height,width

def solve(width,height,values,mask,exhaustive=False):
    """Enumerate small paths; independently implement recurrence on large inputs.
    Ties compare reversed paths: endpoint then predecessor then earlier parents.
    """
    distance=[math.inf]*(width*height);parent=[-1]*(width*height);paths=[None]*(width*height)
    if exhaustive:
        def visit(path,cost):
            y=len(path)-1;x=path[-1];i=y*width+x
            if mask[i]:return
            cost+=values[i];old=paths[i]
            if cost<distance[i] or (cost==distance[i] and (old is None or tuple(reversed(path))<tuple(reversed(old)))):
                distance[i]=cost;paths[i]=path;parent[i]=path[-2] if y else -1
            if y+1<height:
                for nxt in range(max(0,x-1),min(width,x+2)):visit(path+[nxt],cost)
        for x in range(width):visit([x],0)
    else:
        for y in range(height):
            for x in range(width):
                i=y*width+x
                if mask[i]:continue
                if not y:distance[i]=values[i];continue
                p=min(range(max(0,x-1),min(width,x+2)),key=lambda col:(distance[(y-1)*width+col],col))
                if math.isfinite(distance[(y-1)*width+p]):distance[i]=values[i]+distance[(y-1)*width+p];parent[i]=p
    endpoint=min(range(width),key=lambda x:(distance[(height-1)*width+x],x));cost=distance[(height-1)*width+endpoint];seam=None
    if math.isfinite(cost):
        seam=[0]*height;x=endpoint
        for y in range(height-1,-1,-1):seam[y]=x;x=parent[y*width+x]
    return {'cost':cost if math.isfinite(cost) else None,'seam':seam,'distance':distance,'parent':parent}

def remove(width,height,rgba,mask,seam,direction):
    """Filter physical pixels directly, with no application transpose/removal."""
    data=[];newmask=[]
    nw=width-(direction=='vertical');nh=height-(direction=='horizontal')
    for y in range(nh):
        for x in range(nw):
            ox=x+(direction=='vertical' and x>=seam[y]);oy=y+(direction=='horizontal' and y>=seam[x]);i=oy*width+ox
            data.extend(rgba[4*i:4*i+4]);newmask.append(mask[i])
    return nw,nh,bytes(data),bytes(newmask)
