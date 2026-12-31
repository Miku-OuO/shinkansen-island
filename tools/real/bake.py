# second half of stall.py: works out the light and writes the files
import time; T0_ = time.time()
SMP = 32 if FAST else 420; SC.cycles.samples = SMP; SC.render.bake.use_pass_direct = True; SC.render.bake.use_pass_indirect = True; SC.render.bake.use_pass_color = False; SC.render.bake.margin = 4; NAMES = ['stall', 'prox', 'bay', 'edge']; LI = {n: np.zeros((len(AR[n]['p']), 3), np.float32) for n in NAMES}
FM = surf('floorM', None, (.56, .49, .37)); FL.data.materials[0] = FM; FI = bpy.data.images.new('fl', 1000, 440, float_buffer=True); FI.colorspace_settings.name = 'Non-Color'; nd = FM.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = FI; FM.node_tree.nodes.active = nd; FLO = np.zeros((440, 1000, 3), np.float32)
CAMD = bpy.data.cameras.new('pan'); CAMD.type = 'PANO'
try: CAMD.panorama_type = 'EQUIRECTANGULAR'
except Exception: CAMD.cycles.panorama_type = 'EQUIRECTANGULAR'
CAM = bpy.data.objects.new('pan', CAMD); CAM.location = B3((0, 1.6, 3.35)); CAM.rotation_euler = (math.pi / 2, 0, 0); SC.collection.objects.link(CAM); SC.camera = CAM; EW, EH = 1024, 512; ENV = np.zeros((EH, EW, 3), np.float32)
for k in range(3):
    only(k); t = time.time(); SC.cycles.use_denoising = False; SC.cycles.samples = SMP; bpy.ops.object.select_all(action='DESELECT'); [OB[n].select_set(True) for n in NAMES]; bpy.context.view_layer.objects.active = OB['stall']; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS')
    for n in NAMES: a = np.zeros(len(OB[n].data.vertices) * 4, np.float32); OB[n].data.color_attributes['light'].data.foreach_get('color', a); LI[n][:, k] = a.reshape(-1, 4)[:, :3].mean(1)
    t1 = time.time(); SC.cycles.samples = 24 if FAST else 260; select(FL); bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES'); a = np.zeros(1000 * 440 * 4, np.float32); FI.pixels.foreach_get(a); FLO[..., k] = a.reshape(440, 1000, 4)[..., :3].mean(2)
    t2 = time.time(); [setattr(o, 'visible_camera', True) for L_ in LO.values() for o in L_]; SC.cycles.samples = 24 if FAST else 200; SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = EW, EH; SC.render.image_settings.file_format = 'OPEN_EXR'; SC.render.image_settings.color_depth = '32'; SC.render.filepath = os.path.join(DIR, 'env%d.exr' % k); bpy.ops.render.render(write_still=True); q = bpy.data.images.load(SC.render.filepath); a = np.zeros(EW * EH * 4, np.float32); q.pixels.foreach_get(a); ENV[..., k] = a.reshape(EH, EW, 4)[::-1, :, :3].mean(2); [setattr(o, 'visible_camera', False) for L_ in LO.values() for o in L_]; print('light', k, 'shapes %.0f s, floor %.0f s, round %.0f s' % (t1 - t, t2 - t1, time.time() - t2), flush=True)
np.savez(os.path.join(DIR, 'light_%s.npz' % NAME), FLO=FLO, ENV=ENV, **LI)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'write.py'), encoding='utf8').read())
