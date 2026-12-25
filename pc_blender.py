"""Runs inside Blender, in its own window: pc starts Blender with it (blender --python pc_blender.py -- FOLDER). What an agent writes for "pc in blender" comes as a file into FOLDER, is done there and then,
and what it prints goes back the same way. Names stay from one piece to the next. Nobody but the person's own programs can write into that folder, and there is no door to the network."""
import contextlib, io, math, os, sys, time, traceback
import bpy
BOX = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv[:-1] else ''
def place():  # the largest 3D view of the largest window: that is what somebody sees
    w = max(bpy.context.window_manager.windows, key=lambda w: w.width * w.height, default=None); a = max((a for a in w.screen.areas if a.type == 'VIEW_3D'), key=lambda a: a.width * a.height, default=None) if w else None
    return {'window': w, 'screen': w.screen, **({'area': a, 'region': next(r for r in a.regions if r.type == 'WINDOW'), 'space_data': a.spaces.active} if a else {})} if w else {}
def show(secs=0):
    """Draws the window now, in the middle of a piece, so that whoever watches sees what has come so far."""
    bpy.context.view_layer.update(); bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1); time.sleep(secs)
def view(turn=None, up=None, far=None, at=None, shading=None, bare=None, lens=None, camera=None):
    """The 3D view. TURN: degrees round the thing, 0 from the front, 90 from its left side. UP: degrees above it. FAR: how far away. AT: what it looks at. SHADING: SOLID, MATERIAL or RENDERED. BARE: without grid, axes, handles and side panels. CAMERA: through the camera."""
    p = place(); s = p.get('space_data')
    if not s: raise RuntimeError('there is no 3D view in the window')
    r = s.region_3d
    if turn is not None or up is not None:
        from mathutils import Euler
        e = r.view_rotation.to_euler('XYZ'); r.view_perspective = 'PERSP'; r.view_rotation = Euler((math.radians(90 - (up if up is not None else 90 - math.degrees(e.x))), 0, math.radians(turn) if turn is not None else e.z), 'XYZ').to_quaternion()
    if far is not None: r.view_distance = far
    if at is not None: r.view_location = getattr(at, 'location', at)
    if lens: s.lens = lens
    if shading: s.shading.type = shading
    if bare is not None:
        s.overlay.show_overlays = not bare; s.show_gizmo = not bare; s.show_region_ui = s.show_region_toolbar = not bare
    if camera is not None: r.view_perspective = 'CAMERA' if camera else 'PERSP'
    show()
def whole(on=True):
    """The 3D view alone fills the window, without the lists beside it. whole(False) brings them back."""
    p = place(); a = p.get('area')
    if a and bool(p['screen'].show_fullscreen) != on:
        with bpy.context.temp_override(window=p['window'], screen=p['screen'], area=a, region=p['region']): bpy.ops.screen.screen_full_area(use_hide_panels=True)
def empty():
    """Takes away everything that is in the scene."""
    bpy.data.batch_remove([*bpy.data.objects, *bpy.data.meshes, *bpy.data.curves, *bpy.data.materials, *bpy.data.lights, *bpy.data.cameras])
NAMES = {'__name__': 'piece', 'bpy': bpy, 'math': math, 'time': time, 'show': show, 'view': view, 'whole': whole, 'empty': empty}
with contextlib.suppress(ImportError):
    import bmesh, mathutils, numpy; NAMES.update(bmesh=bmesh, mathutils=mathutils, np=numpy, Vector=mathutils.Vector)
def plain(said): return ''.join(l for l in said.getvalue().splitlines(True) if 'Draw window and swap' not in l)  # Blender times every drawing of show()
def done(name, code):  # one piece. -> (did it come to its end, what it has printed)
    said = io.StringIO()
    try:
        c = compile(code, '<piece>', 'exec')
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said), bpy.context.temp_override(**place()): exec(c, NAMES)
        return True, plain(said)
    except BaseException as e:
        q = [f for f in traceback.extract_tb(e.__traceback__) if f.filename == '<piece>']; n = q[-1].lineno if q else getattr(e, 'lineno', None); lines = code.split('\n')
        return False, plain(said) + (f'line {n}: {lines[n - 1].strip()[:200]}\n' if n and n <= len(lines) else '') + f'{type(e).__name__}: {e}'.strip()
def look():
    for f in sorted(x for x in os.listdir(BOX) if x.endswith('.py')):
        p = os.path.join(BOX, f)
        with open(p, encoding='utf-8') as h: code = h.read()
        os.remove(p); ok, said = done(f, code); q = p[:-3]
        with open(q + '.new', 'w', encoding='utf-8') as h: h.write(('ok' if ok else 'no') + '\n' + said)
        os.replace(q + '.new', q + '.out')
    return .03
if BOX and os.path.isdir(BOX):
    bpy.context.preferences.view.show_splash = False  # nobody has to click it away. Only for this one: the settings of the person are not saved
    bpy.app.timers.register(look, persistent=True)
    with open(os.path.join(BOX, 'ready'), 'w') as h: h.write(bpy.app.version_string)
