"""Poly Haven (CC0) files for the view ahead.  python3 get.py FOLDER"""
import sys, os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; PLANTS = ['didelta_spinosa', 'nettle_plant', 'shrub_01', 'shrub_03', 'shrub_04', 'searsia_lucida', 'searsia_burchellii', 'tree_small_02', 'island_tree_01', 'island_tree_02', 'jacaranda_tree', 'grass_medium_01', 'grass_medium_02', 'dandelion_01', 'fern_02', 'weed_plant_02', 'grass_bermuda_01']
TEX = ['gravel_floor', 'gravel_floor_02', 'gravel_stones', 'bicolour_gravel', 'concrete_wall_007', 'precast_concrete_wall', 'concrete_wall_008', 'preconcrete_wall_001', 'leafy_grass', 'withered_grass', 'grass_path_3', 'sparse_grass', 'grey_roof_tiles', 'grey_roof_tiles_02', 'clay_roof_tiles_02', 'roof_tiles_14', 'grey_roof_01', 'plastered_wall_04', 'white_plaster_02', 'weathered_plank_siding', 'box_profile_metal_sheet', 'concrete_block_wall', 'rough_concrete', 'rust_coarse_01']
op = urllib.request.build_opener(); op.addheaders = [('User-Agent', 'asset-fetch/1.0')]
def get(u, f):
    if os.path.exists(f) and os.path.getsize(f): return
    os.makedirs(os.path.dirname(f), exist_ok=True); b = op.open(u, timeout=90).read(); open(f + '.p', 'wb').write(b); os.rename(f + '.p', f)
def files(a): return json.loads(op.open('https://api.polyhaven.com/files/' + a, timeout=40).read())
def plant(a):
    try: j = files(a)['gltf']['1k']['gltf']; get(j['url'], f'{D}/{a}/{a}.gltf'); [get(v['url'], f'{D}/{a}/{k}') for k, v in j['include'].items()]; return a, sum(v['size'] for v in j['include'].values()) >> 20
    except Exception as e: return a, repr(e)
def tex(a):
    try: j = files(a); [get(j[m]['1k']['jpg']['url'], f'{D}/tex/{a}_{s}.jpg') for m, s in (('Diffuse', 'd'), ('nor_gl', 'n'), ('AO', 'a')) if m in j]; return a, 1
    except Exception as e: return a, repr(e)
def sky(a): j = files(a); get(j['hdri']['4k']['hdr']['url'], f'{D}/{a}.hdr'); return a, 1
with ThreadPoolExecutor(8) as p:
    R = [p.submit(plant, a) for a in PLANTS] + [p.submit(tex, a) for a in TEX] + [p.submit(sky, 'kloofendal_48d_partly_cloudy_puresky')]
    print([r.result() for r in R])
