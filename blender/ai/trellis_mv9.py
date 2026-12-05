import os,shutil,sys
from gradio_client import Client, handle_file
c=Client('trellis-community/TRELLIS',token=os.environ['HF_TOKEN'])
g=lambda x: x if isinstance(x,str) else (x.get('path') or x.get('value') or x.get('video'))
c.predict(api_name="/start_session")
print('tab',c.predict(api_name="/lambda_1"))
imgs=[{'image':handle_file(f),'caption':None} for f in ('concept.jpg','side.jpg','rear.jpg')]
pp=c.predict(images=imgs,api_name="/preprocess_images")
print('pp',str(pp)[:300])
for i,x in enumerate(pp): shutil.copy(g(x['image']),f'tr_pre{i}.png')
fr=c.predict(image=handle_file('concept.jpg'),api_name="/preprocess_image")
r=c.predict(image=handle_file(g(fr)),multiimages=[{'image':handle_file(g(x['image'])),'caption':None} for x in pp],seed=0,ss_guidance_strength=7.5,ss_sampling_steps=25,slat_guidance_strength=3,slat_sampling_steps=25,multiimage_algo=sys.argv[1],mesh_simplify=0.9,texture_size=2048,api_name="/generate_and_extract_glb")
print('r',str(r)[:400])
shutil.copy(g(r[2]) or g(r[1]),f'trellis9_{sys.argv[1]}.glb')
try: shutil.copy(g(r[0]),f'trellis9_{sys.argv[1]}.mp4')
except Exception as e: print('vid',e)
