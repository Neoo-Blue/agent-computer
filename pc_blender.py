"""Runs inside Blender, in its own window: pc starts Blender with it (blender --python pc_blender.py -- FOLDER). What an agent writes for "pc in blender" comes as a file into FOLDER, is done there and then,
and what it prints goes back the same way. Names stay from one piece to the next. Nobody but the person's own programs can write into that folder, and there is no door to the network."""
import contextlib, io, math, os, sys, time, traceback
import bpy
BOX = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv[:-1] else ''
def place():  # the largest 3D view of the largest window: that is what somebody sees
    w = max(bpy.context.window_manager.windows, key=lambda w: w.width * w.height, default=None); a = max((a for a in w.screen.areas if a.type == 'VIEW_3D'), key=lambda a: a.width * a.height, default=None) if w else None
    return {'window': w, 'screen': w.screen, **({'area': a, 'region': next(r for r in a.regions if r.type == 'WINDOW'), 'space_data': a.spaces.active} if a else {})} if w else {}
DREW = [0, 0]  # how long the last drawing took, and when it was over
def show(secs=0):
    """Draws the window now, in the middle of a piece, so that whoever watches sees what has come so far. In a heavy scene some of many are left out, so that it does not take minutes."""
    if DREW[0] > .3 and time.time() - DREW[1] < 2 * DREW[0]: return
    t = time.time(); bpy.context.view_layer.update(); bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1); DREW[:] = time.time() - t, time.time(); time.sleep(secs)
def view(turn=None, up=None, far=None, at=None, shading=None, bare=None, lens=None, camera=None):
    """The 3D view. TURN: degrees round the thing, 0 from the front, 90 from its left side. UP: degrees above it. FAR: how far away. AT: what it looks at. SHADING: SOLID, MATERIAL or RENDERED. BARE: without grid, axes, handles and side panels. CAMERA: through the camera."""
    p = place()
    if 'area' not in p and p: max(p['screen'].areas, key=lambda a: a.width * a.height).type = 'VIEW_3D'; p = place()  # a render has taken its place
    s = p.get('space_data')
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
    r.update(); show()
def whole(on=True):
    """The 3D view alone fills the window, without the lists beside it. whole(False) brings them back."""
    p = place(); a = p.get('area')
    if a and bool(p['screen'].show_fullscreen) != on:
        with bpy.context.temp_override(window=p['window'], screen=p['screen'], area=a, region=p['region']): bpy.ops.screen.screen_full_area(use_hide_panels=True)
def render(path, wide=1200, high=1500, samples=64):
    """Renders the picture of the camera into PATH, to be watched in this window. It goes on after the piece: pc wait file PATH 600. view() brings the 3D view back."""
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = wide, high, 100, path; r.image_settings.file_format = 'JPEG' if path.lower().endswith(('.jpg', '.jpeg')) else 'PNG'
    if r.engine == 'CYCLES': s.cycles.samples = samples
    elif hasattr(s.eevee, 'taa_render_samples'): s.eevee.taa_render_samples = samples
    if os.path.isfile(path): os.remove(path)  # an older one would look as if it were done already
    bpy.context.preferences.view.render_display_type = 'AREA'; bpy.ops.render.render('INVOKE_DEFAULT', write_still=True)
def forget():  # the lists of files in a new scene stand in the folder of the person, with their name in it, and would be saved with it
    for s in bpy.data.screens:
        for a in s.areas:
            for x in a.spaces:
                if x.type == 'FILE_BROWSER' and x.params: x.params.directory = b'x' * 900; x.params.directory = b'//'  # the shorter one alone would leave the rest of the old one behind it
def empty():
    """Takes away everything that is in the scene."""
    bpy.data.batch_remove([*bpy.data.objects, *bpy.data.meshes, *bpy.data.curves, *bpy.data.materials, *bpy.data.lights, *bpy.data.cameras])
NAMES = {'__name__': 'piece', 'bpy': bpy, 'math': math, 'time': time, 'show': show, 'view': view, 'whole': whole, 'render': render, 'empty': empty}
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
LAST = []  # what is done, but not yet to be seen: [its file, how it went, since when, how often we have looked]
def look():
    if LAST:  # the answer goes out when the window shows it: drawn, and its new materials worked out (they are white until then)
        q, said, t, n = LAST; LAST[3] += 1
        if (n < 3 or bpy.app.is_job_running('SHADER_COMPILATION')) and time.time() - t < 20: return .03
        with open(q + '.new', 'w', encoding='utf-8') as h: h.write(said)
        os.replace(q + '.new', q + '.out'); LAST.clear()
    f = next(iter(sorted(x for x in os.listdir(BOX) if x.endswith('.py'))), None)
    if f:
        p = os.path.join(BOX, f)
        with open(p, encoding='utf-8') as h: code = h.read()
        os.remove(p); ok, said = done(f, code); LAST[:] = p[:-3], ('ok' if ok else 'no') + '\n' + said, time.time(), 0
        for w in bpy.context.window_manager.windows: [a.tag_redraw() for a in w.screen.areas]
    return .03
if BOX and os.path.isdir(BOX):
    bpy.context.preferences.view.show_splash = False  # nobody has to click it away. Only for this one: the settings of the person are not saved
    if not bpy.data.filepath: forget()
    bpy.app.timers.register(look, persistent=True)
    with open(os.path.join(BOX, 'ready'), 'w') as h: h.write(bpy.app.version_string)
