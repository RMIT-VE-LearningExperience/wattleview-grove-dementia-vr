"""smooth.py (Blender): one cut on each edge with a curved surface, so that no straight line parts show at the shoulder in a near picture. The old points do not move, so the fit to the skin stays. Weights: 8 for each point."""
import bpy,bmesh
def go(o,s=.9):
    g=bmesh.new(); g.from_mesh(o.data); g.normal_update(); n=len(g.verts); bmesh.ops.subdivide_edges(g,edges=g.edges[:],cuts=1,smooth=s,smooth_falloff='LINEAR',use_grid_fill=True); bmesh.ops.triangulate(g,faces=[f for f in g.faces if len(f.verts)>3]); [setattr(f,'smooth',True) for f in g.faces]; g.to_mesh(o.data); g.free()
    for v in o.data.vertices:
        w=sorted(((x.weight,x.group) for x in v.groups),reverse=True); 
        for a,i in w[8:]: o.vertex_groups[i].remove([v.index])
        t=sum(a for a,i in w[:8]) or 1
        for x in v.groups: x.weight/=t
    print('Q smooth',o.name,n,len(o.data.vertices))
