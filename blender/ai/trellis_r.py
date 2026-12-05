import os,shutil,sys
from gradio_client import Client, handle_file
algo,seed,steps,tag=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
c=Client('trellis-community/TRELLIS',token=os.environ['HF_TOKEN'],verbose=False)
g=lambda x: x if isinstance(x,str) else (x.get('path') or x.get('value') or x.get('video'))
c.predict(api_name="/start_session");c.predict(api_name="/lambda_1")
pp=[f'tr_pre{i}.png' for i in range(3)]
r=c.predict(image=handle_file(pp[0]),multiimages=[{'image':handle_file(x),'caption':None} for x in pp],seed=seed,ss_guidance_strength=8.0,ss_sampling_steps=steps,slat_guidance_strength=3.5,slat_sampling_steps=steps,multiimage_algo=algo,mesh_simplify=0.9,texture_size=2048,api_name="/generate_and_extract_glb")
shutil.copy(g(r[2]) or g(r[1]),f'tr_{tag}.glb');print('ok',tag)
