import bpy as b
s=b.context.scene
b.ops.object.delete()
b.ops.mesh.primitive_torus_add(major_radius=1.7,minor_radius=.52,major_segments=96,minor_segments=48,rotation=(.5,.6,.4))
o=b.context.object
b.ops.object.shade_smooth()
m=b.data.materials.new('Copper');m.diffuse_color=(.98,.23,.04,1);m.metallic=.55;m.roughness=.23;o.data.materials.append(m)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.45,.55,.8,1)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=5;s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=600;s.render.filepath='//public/ring.png'
s.cycles.use_denoising=False
b.ops.render.render(write_still=True)
