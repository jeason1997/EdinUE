"""仅控制 Play 会话中的相机副本，退出后编辑器机位保持不变。"""
import math
import unreal as u

def key(name):
    k = u.Key()
    k.import_text(name)
    return k

keys = {s:key(s) for s in 'W S A D Q E LeftShift LeftControl RightMouseButton R Z X Left Right Up Down PageUp PageDown'.split()}

class Flight:
    def __init__(self, world, pc, cameras):
        self.cameras = cameras
        self.index = 0
        self.zone = 0
        self.previous_step = None
        camera = cameras[0]
        self.world, self.pc, self.camera = world, pc, camera
        self.lens = camera.get_cine_camera_component()
        self.lens.set_mobility(u.ComponentMobility.MOVABLE)
        self.home = camera.get_actor_transform()
        self.mm = self.lens.current_focal_length
        try:
            u.WidgetLibrary.set_input_mode_game_only(pc,False)
        except Exception as exc:
            u.log_warning('BridgeFly focus: '+str(exc))
        u.log('BridgeFly ready '+camera.get_path_name())

    def update(self, dt):
        down = lambda name: self.pc.is_input_key_down(keys[name])
        axis = lambda a,b: int(down(a))-int(down(b))
        pressed = axis('PageDown','PageUp')
        if self.previous_step is None and pressed:
            return
        step = pressed if pressed != self.previous_step else 0
        if self.zone:
            step = self.previous_step if not pressed else 0
        self.previous_step = pressed
        if step and self.zone:
            target = (self.zone - 1 + step) % 14 + 1
            name = '/Game/Zones/Street%02d' % target
            from pathlib import Path
            if (Path(__file__).resolve().parents[1]/'Zones'/('Street%02d.umap' % target)).is_file():
                u.GameplayStatics.open_level(self.world,name)
            return
        if step:
            self.camera.set_actor_transform(self.home,False,True)
            self.lens.set_editor_property('current_focal_length',self.mm)
            self.index = (self.index + step) % len(self.cameras)
            self.camera = self.cameras[self.index]
            self.lens = self.camera.get_cine_camera_component()
            self.lens.set_mobility(u.ComponentMobility.MOVABLE)
            self.home = self.camera.get_actor_transform()
            self.mm = self.lens.current_focal_length
        if step or self.pc.get_view_target() != self.camera:
            self.pc.set_view_target_with_blend(self.camera,0.0)
        c = self.camera
        if down('R'):
            c.set_actor_transform(self.home,False,True)
            self.lens.set_editor_property('current_focal_length', self.mm)
            return
        x,y = axis('W','S'),axis('D','A')
        z = axis('E','Q')
        zoom = axis('X','Z')
        dx,dy = self.pc.get_input_mouse_delta() if down('RightMouseButton') else (0,0)
        sensitivity = min(2, self.mm/max(1,self.lens.current_focal_length))
        yaw = (dx*.38+axis('Right','Left')*dt*15)*sensitivity
        pitch = (dy*.38+axis('Up','Down')*dt*15)*sensitivity
        if yaw or pitch:
            r = c.get_actor_rotation()
            c.set_actor_rotation(u.Rotator(roll=0,pitch=max(-89,min(89,r.pitch+pitch)),yaw=r.yaw+yaw),True)
        if x or y or z:
            speed = 1500 if down('LeftShift') else 45 if down('LeftControl') else 300
            direction = c.get_actor_forward_vector()*float(x)+c.get_actor_right_vector()*float(y)+u.Vector(0,0,z)
            c.set_actor_location(c.get_actor_location()+direction*(speed*dt/math.sqrt(x*x+y*y+z*z)),False,True)
        if zoom:
            self.lens.set_editor_property('current_focal_length', max(12,min(300,self.lens.current_focal_length*math.exp(dt*zoom))))

flight = None
failed = False
def tick(dt):
    global flight, failed
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        flight, failed = None, False
        return
    if failed:
        return
    try:
        if flight is None or flight.world != world:
            import re
            zone=re.search(r'Street(0[1-9]|1[0-4])$',world.get_name())
            if 'UEDPIE_' not in world.get_path_name() or not zone and not world.get_name().endswith(('FullView','CinemaView')):
                return
            pc = u.GameplayStatics.get_player_controller(world,0)
            if not pc:
                return
            import json
            from pathlib import Path
            root = Path(__file__).resolve().parents[2]
            source = root/'Work/Full/Cameras.json'
            if not source.exists():
                source = root/'Work/Verify/Work/Full/Cameras.json'
            labels=json.loads(source.read_text(encoding='utf8'))
            actors={a.get_actor_label():a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CineCameraActor)}
            cameras=[actors[v['name']] for _,v in sorted(labels.items()) if v['name'] in actors]
            if not cameras:
                return
            flight = Flight(world,pc,cameras)
            flight.zone=int(zone.group(1)) if zone else 0
        if not u.GameplayStatics.is_game_paused(world):
            flight.update(min(dt,.08))
    except Exception as exc:
        failed = True
        u.log_error('BridgeFly: '+repr(exc))

def install():
    previous = globals().get('handle')
    if previous is not None:
        u.unregister_slate_post_tick_callback(previous)
    globals()['handle'] = u.register_slate_post_tick_callback(tick)
    u.log('BridgeFly installed')
