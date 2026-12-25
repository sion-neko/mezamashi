import sys
from k import *;import tl,os
D=build();S=bpy.context.scene;h.setup(int(sys.argv[1]),int(sys.argv[2]));S.render.threads_mode='FIXED';S.render.threads=4
# clocks as standing: only the wall above them is used
for c in sys.argv[3].split(','):
    for fl in(0,1):
        for i,l in enumerate(D['fl']):l.energy=[34,20,0][i]*fl
        aim(D,*tl.CAM[c]);S.render.filepath=os.path.abspath(f'{sys.argv[4]}/ban_{c}_{fl}.png');bpy.ops.render.render(write_still=True)
