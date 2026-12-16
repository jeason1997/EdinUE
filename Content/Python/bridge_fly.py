"""Free camera for BridgeView in Play In Editor. Never move the editor actor."""
import math
import unreal as u

def key(name):
    k = u.Key()
    k.import_text(name)
    return k

keys = {s:key(s) for s in 'W S A D Q E LeftShift LeftControl RightMouseButton R Z X Left Right Up Down'.split()}

class Flight:
    def __init__(self, world, pc, camera):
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
            if 'UEDPIE_' not in world.get_path_name() or not world.get_name().endswith('BridgeView'):
                return
            pc = u.GameplayStatics.get_player_controller(world,0)
            if not pc:
                return
            camera = u.GameplayStatics.get_actor_of_class(world,u.CineCameraActor)
            if not camera:
                return
            flight = Flight(world,pc,camera)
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


