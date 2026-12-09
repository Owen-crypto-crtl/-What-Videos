import sys, random
sys.path.insert(0, '/home/claude/space')
random.seed(2)
import toy
s = toy.reset()
toy.ground(); toy.road(0)
for i, y in enumerate(range(-10, 120, 14)):
    toy.house((-14, y, 0), wall=[(1, .95, .85), (.7, .85, 1), (1, .8, .85)][i % 3], roof=[(.85, .2, .15), (.2, .35, .8), (.3, .6, .3)][i % 3], rot_z=-90)
    toy.house((14, y + 6, 0), wall=[(.95, .9, .6), (1, .95, .85), (.75, 1, .8)][i % 3], roof=[(.2, .35, .8), (.85, .2, .15), (.9, .5, .1)][i % 3], rot_z=90)
    toy.palm((-8.5, y + 6), 1.0); toy.tree((8.5, y), 0.9)
toy.car((-2.5, 18, 0), (0.95, 0.15, 0.15)); toy.car((2.5, 34, 0), (0.15, 0.4, 0.95), 180)
# main character (yellow hoodie) + friend
toy.blocky((0.8, 0, 0), rot_z=8, skin="brown", top=(1.0, 0.78, 0.05), pants=(0.15, 0.2, 0.45), hair="fade", face="happy", arm_r=-25, arm_l=10, leg_swing=12)
toy.blocky((-3.2, 3.5, 0), rot_z=25, skin="light", top=(0.9, 0.15, 0.2), pants=(0.1, 0.1, 0.12), hair="blond", hair_col=(0.95, 0.75, 0.25), face="shock", arm_l=-60, arm_r=-60, scale=0.95)
toy.sun(e=5.0)
toy.camera((3.5, -11, 4.2), (0, 2, 3.4), lens=30)
s.render.filepath = '/home/claude/space/toy_test.png'
bpy = toy.bpy; bpy.ops.render.render(write_still=True)
