from gradio_client import Client, handle_file
import shutil
c=Client('tencent/Hunyuan3D-2')
r=c.predict(caption=None,image=handle_file('trellis_pre.png'),steps=30,guidance_scale=5.0,seed=1234,octree_resolution=256,check_box_rembg=True,num_chunks=8000,randomize_seed=False,api_name="/generation_all")
print(r)
shutil.copy(r[0],'hy_white.glb'); shutil.copy(r[1],'hy_tex.glb')
