"""Run with Blender in background mode. No scripts, files or render results are written."""
import bpy
def check(flag):
    if not flag:
        raise ValueError("Project verification failed")
def tracks(ob):
    return [fc for layer in ob.animation_data.action.layers
            for strip in layer.strips for group in strip.channelbags for fc in group.fcurves]
def main():
    data=bpy.data
    check(not list(bpy.utils.blend_paths()) and not data.libraries and not data.texts and not data.cache_files)
    check(len(data.scenes)==3)
    print('STRATA Blender',bpy.app.version_string,bpy.app.build_hash.decode())
    print('STRATA Missing external dependencies: 0')
    expected=[('S01',1,96),('S02',97,384),('S03',385,576)]
    for name,start,end in expected:
        sc=data.scenes[name]
        check((sc.frame_start,sc.frame_end)==(start,end))
        render=sc.render
        check((render.resolution_x,render.resolution_y,render.resolution_percentage,render.fps,render.fps_base)==(1920,1080,100,24,1))
        check((render.image_settings.file_format,render.image_settings.color_depth)==('PNG','16'))
        check(render.engine=='CYCLES')
        cam=sc.camera
        rig,=[x for x in sc.objects if x.type=='ARMATURE']
        check(len(rig.pose.bones)==6 and len(sc.objects)==233)
        check(cam.name=='CAM_'+name and cam.type=='CAMERA')
        for ob,count in [(rig,576),(cam,end-start+1)]:
            anim=tracks(ob)
            check(len(anim)>0 and all(len(c.keyframe_points)==count for c in anim))
        print('STRATA',name,start,end,'objects',len(sc.objects),'bones',len(rig.pose.bones),'camera',cam.name,'samples',end-start+1)
    print('STRATA Project checks passed.')
main()
