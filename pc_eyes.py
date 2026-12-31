"""Windows' own eyes for pc: open windows, their controls and what is written in them, straight from the system.
Plain ctypes, no packages, no helper program. The words are those of agent-desktop, so learned steps keep working.

  windows()                      open windows, the front one first
  tree(hwnd, limit, secs)        the controls of a window in reading order, in one question to the program
  popups(pid)                    open menus, drop-down lists and flyouts, which are windows of their own; read them with tree()
  focused()                      the control that has the keyboard, or None
  text_of(ref_id)                all the text in a control, to check that what was typed arrived
  act(ref_id, what, value)       press, set, focus, select, expand, collapse, show
  get_ready()                    starts the slow parts in the background

Whatever goes wrong is raised as Eyes: .code is a word of agent-desktop, .sent says whether the program may have received something.
A program that hangs costs SECS at most: only our worker thread waits for it, and it is left behind."""
import ctypes, re, struct, threading, time
from ctypes import (PYFUNCTYPE, WINFUNCTYPE, byref, c_double, c_int, c_long, c_size_t, c_ssize_t, c_ubyte, c_uint, c_ulonglong, c_ushort, c_void_p,
                    c_wchar_p, create_unicode_buffer, sizeof, wstring_at)
from queue import SimpleQueue


class Eyes(Exception):
    def __init__(self, code, text, sent=False): super().__init__(text); self.code, self.sent = code, sent


# ---- Windows calls. Every handle and pointer is declared: Python would cut undeclared ones to 32 bits
class POINT(ctypes.Structure): _fields_ = [('x', c_int), ('y', c_int)]
class RECT(ctypes.Structure): _fields_ = [('left', c_int), ('top', c_int), ('right', c_int), ('bottom', c_int)]
class UNICODE_STRING(ctypes.Structure): _fields_ = [('bytes', c_ushort), ('room', c_ushort), ('text', c_void_p)]
class PROCESS_NAME(ctypes.Structure): _fields_ = [('pid', c_void_p), ('name', UNICODE_STRING)]
class COMBOBOXINFO(ctypes.Structure): _fields_ = [('size', c_uint), ('item', RECT), ('button', RECT), ('state', c_uint), ('combo', c_void_p), ('edit', c_void_p), ('list', c_void_p)]
HANDLE = OUT = c_void_p
EACH = WINFUNCTYPE(c_int, HANDLE, c_void_p)

def _dll(name, **calls):
    dll = ctypes.WinDLL(name, use_last_error=True)
    for f, (result, *args) in calls.items(): getattr(dll, f).restype, getattr(dll, f).argtypes = result, args
    return dll
user32 = _dll('user32',
    EnumWindows=(c_int, EACH, c_void_p), EnumChildWindows=(c_int, HANDLE, EACH, c_void_p), GetAncestor=(HANDLE, HANDLE, c_uint), GetDesktopWindow=(HANDLE,), FindWindowExW=(HANDLE, HANDLE, HANDLE, c_wchar_p, c_wchar_p), GetParent=(HANDLE, HANDLE),
    GetForegroundWindow=(HANDLE,), IsWindow=(c_int, HANDLE), IsWindowVisible=(c_int, HANDLE), IsIconic=(c_int, HANDLE), IsHungAppWindow=(c_int, HANDLE), GetWindowRect=(c_int, HANDLE, OUT),
    GetWindowTextW=(c_int, HANDLE, OUT, c_int), GetClassNameW=(c_int, HANDLE, OUT, c_int), GetWindowLongW=(c_int, HANDLE, c_int), GetWindowThreadProcessId=(c_uint, HANDLE, OUT),
    SendMessageTimeoutW=(c_size_t, HANDLE, c_uint, c_size_t, c_void_p, c_uint, c_uint, OUT), PostMessageW=(c_int, HANDLE, c_uint, c_size_t, c_void_p), GetComboBoxInfo=(c_int, HANDLE, OUT), GetDlgCtrlID=(c_int, HANDLE), GetWindow=(HANDLE, HANDLE, c_uint), GetSystemMetrics=(c_int, c_int), GetLastInputInfo=(c_int, OUT),
    WindowFromPoint=(HANDLE, POINT), ClientToScreen=(c_int, HANDLE, OUT), GetClientRect=(c_int, HANDLE, OUT), GetMenu=(HANDLE, HANDLE), GetMenuItemCount=(c_int, HANDLE), GetMenuStringW=(c_int, HANDLE, c_uint, OUT, c_int, c_uint))
dwmapi = _dll('dwmapi', DwmGetWindowAttribute=(c_long, HANDLE, c_uint, OUT, c_uint))
ntdll = _dll('ntdll', NtQuerySystemInformation=(c_long, c_int, OUT, c_uint, OUT))
kernel32 = _dll('kernel32', OpenProcess=(HANDLE, c_uint, c_int, c_uint), CloseHandle=(c_int, HANDLE), GetCurrentProcessId=(c_uint,), GetTickCount=(c_uint,), QueryFullProcessImageNameW=(c_int, HANDLE, c_uint, OUT, OUT),
    VirtualAllocEx=(c_void_p, HANDLE, c_void_p, c_size_t, c_uint, c_uint), VirtualFreeEx=(c_int, HANDLE, c_void_p, c_size_t, c_uint), WriteProcessMemory=(c_int, HANDLE, c_void_p, OUT, c_size_t, OUT), ReadProcessMemory=(c_int, HANDLE, c_void_p, OUT, c_size_t, OUT), IsWow64Process=(c_int, HANDLE, OUT))
advapi32 = _dll('advapi32', OpenProcessToken=(c_int, HANDLE, c_uint, OUT), GetTokenInformation=(c_int, HANDLE, c_int, OUT, c_uint, OUT))
ole32 = _dll('ole32', CoInitializeEx=(c_long, c_void_p, c_uint), CoCreateInstance=(c_long, OUT, c_void_p, c_uint, OUT, OUT))
oleaut32 = _dll('oleaut32', SysAllocStringLen=(c_void_p, OUT, c_uint), VariantClear=(c_long, OUT))
_free = PYFUNCTYPE(None, c_void_p)(ctypes.cast(oleaut32.SysFreeString, c_void_p).value)

def _real_pixels():  # on a screen set to 150% Windows tells a program made-up positions until it says that it can do without
    for how in (lambda: user32.SetProcessDpiAwarenessContext(c_void_p(-4)), lambda: user32.SetProcessDpiAwarenessContext(c_void_p(-3)),
                lambda: ctypes.WinDLL('shcore').SetProcessDpiAwareness(2) == 0, lambda: user32.SetProcessDPIAware()):
        try:
            if how(): return
        except (AttributeError, OSError): pass  # an older Windows
_real_pixels()


# ---- the open windows
VISIBLE_FRAME, CLOAKED = 9, 14  # what the desktop manager knows: the frame a person sees, without the invisible edge; hidden by Windows itself
TOOL, NOACTIVATE, CLICK_THROUGH = 0x80, 0x8000000, 0x20  # extended styles

def _handles():  # from the top of the stack down
    found = []; user32.EnumWindows(EACH(lambda h, _: found.append(h) or 1), None); return found
def _class(h): b = create_unicode_buffer(256); user32.GetClassNameW(h, b, 256); return b.value
def _title(h): b = create_unicode_buffer(200); user32.GetWindowTextW(h, b, 200); return b.value
def _style(h): return user32.GetWindowLongW(h, -20) & 0xffffffff
def _pid(h): p = c_uint(); user32.GetWindowThreadProcessId(h, byref(p)); return p.value
def _rect(h): r = RECT(); user32.GetWindowRect(h, byref(r)); return r
def _box(r): return {'x': r.left, 'y': r.top, 'width': max(r.right - r.left, 0), 'height': max(r.bottom - r.top, 0)}
def _shown(h):  # visible, with a size, and not hidden by Windows itself (an app that sleeps, another desktop)
    if not user32.IsWindowVisible(h): return False
    r, c = _rect(h), c_uint(); return r.right > r.left and r.bottom > r.top and (dwmapi.DwmGetWindowAttribute(h, CLOAKED, byref(c), 4) != 0 or not c.value)
def clear(h, own=False):  # nothing lies over it and all of it is on the screen: what the screen shows there is this window. OWN: with whatever belongs to it and lies on it, a menu, a dialog, a ruler: that is what a person sees there, and what a click there reaches
    def seen(o): r = RECT(); return r if not dwmapi.DwmGetWindowAttribute(o, VISIBLE_FRAME, byref(r), sizeof(r)) and r.right > r.left else _rect(o)  # without the invisible borders
    a = seen(h); X, Y, W, T = (user32.GetSystemMetrics(i) for i in (76, 77, 78, 79))
    if a.left < X or a.top < Y or a.right > X + W or a.bottom > Y + T: return False
    for o in _handles():
        if o == h: return True
        if _shown(o) and not _style(o) & CLICK_THROUGH and not (own and _belongs(o, h, _pid(h))):  # not another document of the same program
            b = seen(o); w, t = min(a.right, b.right) - max(a.left, b.left), min(a.bottom, b.bottom) - max(a.top, b.top)
            if w > 0 and t > 0 and w * t > 200: return False
    return False
def _hosted(h):  # an app from the Store lives inside a frame that belongs to another program: the app is meant
    child = None
    while child := user32.FindWindowExW(h, child, 'Windows.UI.Core.CoreWindow', None):
        if _pid(child) != _pid(h): return _pid(child)
def _program(pid):  # asks for one process by its number: that needs no rights to it and takes microseconds, a list of all processes 13 ms
    b = create_unicode_buffer(1024); q = PROCESS_NAME(pid, UNICODE_STRING(0, 2046, ctypes.addressof(b)))
    if ntdll.NtQuerySystemInformation(88, byref(q), sizeof(q), None) == 0 and q.name.bytes: return b[:q.name.bytes // 2].rsplit('\\', 1)[-1]
    p, n = kernel32.OpenProcess(0x1000, 0, pid), c_uint(1024)
    if not p: return ''
    ok = kernel32.QueryFullProcessImageNameW(p, 0, b, byref(n)); kernel32.CloseHandle(p); return b.value.rsplit('\\', 1)[-1] if ok else ''
def _rank(pid):  # how far Windows trusts a process: 0x2000 for ordinary programs, 0x3000 when run as administrator; 0 when it does not say
    p, t, b, n = kernel32.OpenProcess(0x1000, 0, pid), c_void_p(), (c_ubyte * 128)(), c_uint()
    if not p: return 0
    ok = advapi32.OpenProcessToken(p, 8, byref(t)); kernel32.CloseHandle(p)
    if not ok: return 0
    ok = advapi32.GetTokenInformation(t, 25, b, 128, byref(n)); kernel32.CloseHandle(t); sid = ok and c_void_p.from_buffer(b).value
    return c_uint.from_address(sid + 4 + 4 * c_ubyte.from_address(sid + 1).value).value if sid else 0

def _little(h): r = _rect(h); return r.right - r.left < 300 or r.bottom - r.top < 200 or _class(h) in ('Shell_TrayWnd', 'Shell_SecondaryTrayWnd', 'Progman', 'WorkerW', 'pc pointer')
def _own_bar(h): return user32.GetWindowLongW(h, -16) & 0xC00000 == 0xC00000 and user32.GetWindowTextLengthW(h) > 0 and _class(h) not in NO_POPUP | POPUP  # a small window with a bar and a name of its own, such as a ruler, a list of layers, a dialog that floats: a window like any other, whatever it calls itself. No menu has that
def windows():
    """The windows a person means, by the rules and with the names of agent-desktop: the front one first, then from the top of the stack down."""
    get_ready(); front, out = user32.GetForegroundWindow(), []; all_ = _handles()
    if front and front not in all_ and user32.IsWindow(front) and user32.GetAncestor(front, 1) == user32.GetDesktopWindow(): all_ = [front, *all_]  # some windows of Windows itself are in no list
    for h in all_:
        if not _shown(h) or _style(h) & TOOL and not _own_bar(h) and (h != front or _little(h)): continue  # the window in front counts, whatever it calls itself: Windows asks in such a one which program shall open a file
        cls = _class(h); pid = cls == 'ApplicationFrameWindow' and _hosted(h) or _pid(h)
        if not pid or cls == BRIDGE and h != front or _of_forms(h): continue  # closed this very moment. Or only the frame around a menu or an explanation, which popups() tells
        title = create_unicode_buffer(512); user32.GetWindowTextW(h, title, 512); small = bool(user32.IsIconic(h)); r = RECT()
        if small or dwmapi.DwmGetWindowAttribute(h, VISIBLE_FRAME, byref(r), sizeof(r)) or r.right <= r.left: r = _rect(h)
        out.append({'id': f'w-{h}', 'app_name': _program(pid), 'title': title.value, 'pid': pid, 'bounds': _box(r), 'is_focused': h == front,
                    'visible': True, 'minimized': small, 'accessible': True, 'hwnd': h, 'cls': cls})
    return sorted(out, key=lambda w: not w['is_focused'])

WITH_KEYS = ('menuitem', 'menubutton', 'button', 'checkbox', 'radiobutton'); KEYS_BEHIND = re.compile(r'(.*\S)\s+((?:(?:Ctrl|Strg|Alt|Shift|Umschalt|Meta)\+)+[^\s+]+|F\d\d?|Del|Ins|Esc|Backspace|PgUp|PgDown)$')
POPUP = {'#32768', 'ComboLBox', 'Xaml_WindowedPopupClass', 'Microsoft.UI.Content.PopupWindowSiteBridge', 'Net UI Tool Window', 'Auto-Suggest Dropdown', 'DropDown'}
NO_POPUP = {'tooltips_class32', 'SysShadow', 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd', 'Progman', 'WorkerW', 'IME', 'MSCTFIME UI', 'CiceroUIWndFrame', 'MSO_BORDEREFFECT_WINDOW_CLASS'}
def box(h): return _box(_rect(h))
def popups(pid):
    """The windows of open menus, drop-down lists and flyouts of a process, the topmost first. windows() leaves them out, but for the
    menus of Chromium, which agent-desktop lists as well."""
    def is_one(h):
        if _pid(h) != pid or not _shown(h): return False
        s, c = _style(h), _class(h)
        if s & CLICK_THROUGH or c in NO_POPUP or user32.IsHungAppWindow(h): return False  # shadows and hints; and WinUI leaves dead popups behind
        return bool(s & (TOOL | NOACTIVATE)) and not _own_bar(h) or c in POPUP or _of_forms(h)
    return [h for h in _handles() if is_one(h)]
def _of_forms(h):  # a menu of Windows Forms: a bare window without a name, on top of everything. The style of a class stands in its name there, and only a menu throws a shadow or keeps the picture of what lies behind it
    m = re.match(r'WindowsForms10\.Window\.([0-9a-f]+)\.', _class(h)); return bool(m) and bool(int(m[1], 16) & 0x20800) and user32.GetWindowLongW(h, -16) & 0x80C00000 == 0x80000000 and bool(_style(h) & 8) and not user32.GetWindowTextLengthW(h)
def in_menu(h, home):  # what is in the menu H. One of Windows Forms tells nothing itself: that stands in the tree of the window HOME, below the thing that has unfolded it, and most of it is said to be out of sight
    if not _of_forms(h): return tree(h, secs=.4)
    r, t, held = box(h), tree(home, secs=.6), {}
    for n in t:
        b, up = n['bounds'], n.get('up')
        if up is not None and b['width'] and r['x'] <= b['x'] + b['width'] / 2 < r['x'] + r['width'] and r['y'] <= b['y'] + b['height'] / 2 < r['y'] + r['height'] and t[up]['role'] in ('menuitem', 'menubutton', 'splitbutton', 'button'): held.setdefault(up, []).append({**n, 'up': None, 'states': [s for s in n['states'] if s != 'offscreen']})
    return max(held.values(), key=len, default=[])
def open_menus(pid): return [h for h in popups(pid) if _class(h) in POPUP or _of_forms(h)]  # without the tools that some programs let float beside their window all the time
def hints(pid): return [h for h in _handles() if _pid(h) == pid and _shown(h) and (_style(h) & CLICK_THROUGH or _class(h) in NO_POPUP)]  # the little explanations that come up under the pointer, and shadows
HINTS = {}  # window of WinUI: where it was when it was asked last, and whether it only explains something
def a_hint(h):  # WinUI shows its explanations in the same kind of window as its menus, and often in the very same one, one after the other: only what stands in it tells them apart
    if _class(h) not in (BRIDGE, 'Xaml_WindowedPopupClass'): return False
    b = tuple(box(h).values())
    if HINTS.get(h, ('',))[0] != b:
        try: its = {n['role'] for n in tree(h, secs=.3)} - {'group', 'window'}
        except Eyes: return False
        if not its: return False  # it has come up this very moment and is still empty
        len(HINTS) > 200 and HINTS.clear(); HINTS[h] = b, 'tooltip' in its
    return HINTS[h][1]


# ---- UI Automation. Places in the tables of functions, numbers and structures are those of the type library inside UIAutomationCore.dll;
# test_eyes.py reads it and compares every one
CLIENT = 'E22AD333-B25F-460C-83D0-0581107395C9'  # CUIAutomation8. The older CUIAutomation has no time limits
INTERFACE = {
    'IUIAutomation2': '34723AFF-0C9D-49D0-9896-7AB52DF8CD8A', 'IUIAutomationInvokePattern': 'FB377FBE-8EA6-46D5-9C73-6499642D3059',
    'IUIAutomationTogglePattern': '94CF8058-9B8D-4AB9-8BFD-4CD0A33C8C70', 'IUIAutomationExpandCollapsePattern': '619BE086-1F4E-4EE4-BAFA-210128738730',
    'IUIAutomationSelectionItemPattern': 'A8EFA66A-0FDA-421A-9194-38021F3578EA', 'IUIAutomationValuePattern': 'A94CD8B1-0844-4CD6-9D2D-640537AB39E9',
    'IUIAutomationRangeValuePattern': '59213F4F-7346-49E5-B120-80555987A148', 'IUIAutomationLegacyIAccessiblePattern': '828055AD-355B-4435-86D5-3B51C14A9B1B',
    'IUIAutomationGridPattern': '414C3CDC-856B-4F5B-8538-3131C6302550', 'IUIAutomationGridItemPattern': '78F8EF57-66C3-4E09-BD7C-E79B2004894D',
    'IUIAutomationScrollItemPattern': 'B488300F-D015-4F19-9C29-BB595E3645EF', 'IUIAutomationScrollPattern': '88F4D42A-E881-459D-A77C-73BBBB7E02DC', 'IUIAutomationTextPattern': '32EBA289-3583-42C9-9C59-3B6D9A1E9B6A',
    'IUIAutomationItemContainerPattern': 'C690FDB2-27A8-423C-812D-429773C9084E', 'IUIAutomationVirtualizedItemPattern': '6BA3D7A6-04CF-4F11-8793-A8D1CDE9969F'}
PATTERN = {'Invoke': 10000, 'Value': 10002, 'RangeValue': 10003, 'ExpandCollapse': 10005, 'Grid': 10006, 'GridItem': 10007, 'SelectionItem': 10010, 'Scroll': 10004, 'Text': 10014, 'Toggle': 10015, 'ScrollItem': 10017, 'LegacyIAccessible': 10018, 'ItemContainer': 10019, 'VirtualizedItem': 10020}
PROPERTY = {  # fetched along with every control
    'BoundingRectangle': 30001, 'ControlType': 30003, 'Name': 30005, 'HasKeyboardFocus': 30008, 'IsKeyboardFocusable': 30009, 'IsEnabled': 30010, 'AutomationId': 30011,
    'ProcessId': 30002, 'ClassName': 30012, 'HelpText': 30013, 'LabeledBy': 30018, 'IsPassword': 30019, 'NativeWindowHandle': 30020, 'IsOffscreen': 30022, 'IsRequiredForForm': 30025, 'IsGridItemPatternAvailable': 30029, 'IsGridPatternAvailable': 30030,
    'IsInvokePatternAvailable': 30031, 'IsScrollPatternAvailable': 30034, 'IsScrollItemPatternAvailable': 30035, 'IsTableItemPatternAvailable': 30039, 'IsTextPatternAvailable': 30040,
    'ValueValue': 30045, 'ValueIsReadOnly': 30046, 'RangeValueValue': 30047, 'RangeValueIsReadOnly': 30048, 'SelectionCanSelectMultiple': 30060, 'ExpandCollapseExpandCollapseState': 30070,
    'WindowIsModal': 30077, 'SelectionItemIsSelected': 30079, 'ToggleToggleState': 30086, 'IsItemContainerPatternAvailable': 30108, 'FullDescription': 30159, 'IsDialog': 30174}
SLOW = {'RangeValueMaximum': 30050, 'AcceleratorKey': 30006, 'AccessKey': 30007, 'LegacyIAccessibleState': 30096, 'LegacyIAccessibleDefaultAction': 30100}  # these go through the old interface and cost a third of the whole question, so only FULL asks for them
OFFER = {'IsExpandCollapsePatternAvailable': 30028, 'IsRangeValuePatternAvailable': 30033, 'IsSelectionItemPatternAvailable': 30036, 'IsSelectionPatternAvailable': 30037,
         'IsTogglePatternAvailable': 30041, 'IsValuePatternAvailable': 30043}  # only for conditions: when reading, the state of the pattern says it too
NUMBER = {**PROPERTY, **SLOW, **OFFER}
ELEMENT, CHILDREN, SUBTREE, SUBSTRING = 1, 2, 7, 2  # how far a question reaches; a condition that a text is somewhere in a property

class VARIANT(ctypes.Structure): _fields_ = [('kind', c_ushort), ('pad', c_ushort * 3), ('value', c_ulonglong), ('more', c_ulonglong)]
INT, REAL, TEXT, BOOL = 3, 5, 8, 11  # kinds of VARIANT

METHOD = {'IUIAutomationElement.get_CurrentBoundingRectangle': (43, OUT),
    'IUIAutomation.ElementFromHandle': (6, HANDLE, OUT),
    'IUIAutomationElement.FindAllBuildCache': (8, c_int, c_void_p, c_void_p, OUT), 'IUIAutomation.ElementFromPoint': (7, POINT, OUT), 'IUIAutomation.ElementFromPointBuildCache': (11, POINT, c_void_p, OUT),
      # interface.method: place in the table, arguments. get_ and put_ are the two halves of a property
    'IUnknown.Release': (2,),
    'IUIAutomation.CompareElements': (3, c_void_p, c_void_p, OUT), 'IUIAutomation.GetRootElement': (5, OUT), 'IUIAutomation.ElementFromHandleBuildCache': (10, HANDLE, c_void_p, OUT), 'IUIAutomation.GetFocusedElementBuildCache': (12, c_void_p, OUT),
    'IUIAutomation.get_RawViewWalker': (16, OUT), 'IUIAutomation.get_RawViewCondition': (17, OUT), 'IUIAutomation.get_ControlViewCondition': (18, OUT), 'IUIAutomation.CreateCacheRequest': (20, OUT),
    'IUIAutomation.CreatePropertyConditionEx': (24, c_int, VARIANT, c_int, OUT), 'IUIAutomation.CreateAndConditionFromNativeArray': (27, OUT, c_int, OUT),
    'IUIAutomation.CreateOrConditionFromNativeArray': (30, OUT, c_int, OUT), 'IUIAutomation.CreateNotCondition': (31, c_void_p, OUT),
    'IUIAutomation2.put_AutoSetFocus': (59, c_int), 'IUIAutomation2.put_ConnectionTimeout': (61, c_uint), 'IUIAutomation2.put_TransactionTimeout': (63, c_uint),
    'IUIAutomationCacheRequest.AddProperty': (3, c_int), 'IUIAutomationCacheRequest.put_TreeScope': (7, c_int), 'IUIAutomationCacheRequest.put_TreeFilter': (9, c_void_p),
    'IUIAutomationTreeWalker.GetParentElement': (3, c_void_p, OUT), 'IUIAutomationTreeWalker.GetParentElementBuildCache': (9, c_void_p, c_void_p, OUT), 'IUIAutomationElementArray.get_Length': (3, OUT), 'IUIAutomationElementArray.GetElement': (4, c_int, OUT),
    'IUIAutomationElement.SetFocus': (3,), 'IUIAutomationElement.FindFirst': (5, c_int, c_void_p, OUT), 'IUIAutomationElement.FindAll': (6, c_int, c_void_p, OUT),
    'IUIAutomationElement.BuildUpdatedCache': (9, c_void_p, OUT), 'IUIAutomationElement.GetCachedPropertyValue': (12, c_int, OUT), 'IUIAutomationElement.GetCachedPropertyValueEx': (13, c_int, c_int, OUT),
    'IUIAutomationElement.GetCurrentPatternAs': (14, c_int, OUT, OUT), 'IUIAutomationElement.GetCachedChildren': (19, OUT), 'IUIAutomationElement.get_CurrentProcessId': (20, OUT), 'IUIAutomationElement.get_CurrentControlType': (21, OUT),
    'IUIAutomationElement.get_CurrentName': (23, OUT), 'IUIAutomationElement.get_CurrentIsPassword': (35, OUT), 'IUIAutomationElement.get_CurrentNativeWindowHandle': (36, OUT),
    'IUIAutomationElement.get_CachedControlType': (53, OUT), 'IUIAutomationElement.get_CachedName': (55, OUT), 'IUIAutomationElement.get_CachedHasKeyboardFocus': (58, OUT),
    'IUIAutomationElement.get_CachedIsKeyboardFocusable': (59, OUT), 'IUIAutomationElement.get_CachedIsEnabled': (60, OUT), 'IUIAutomationElement.get_CachedAutomationId': (61, OUT),
    'IUIAutomationElement.get_CachedClassName': (62, OUT), 'IUIAutomationElement.get_CachedIsPassword': (67, OUT), 'IUIAutomationElement.get_CachedIsOffscreen': (70, OUT),
    'IUIAutomationElement.get_CachedIsRequiredForForm': (73, OUT), 'IUIAutomationElement.get_CachedBoundingRectangle': (75, OUT), 'IUIAutomationElement.get_CachedLabeledBy': (76, OUT),
    'IUIAutomationInvokePattern.Invoke': (3,), 'IUIAutomationTogglePattern.Toggle': (3,), 'IUIAutomationExpandCollapsePattern.Expand': (3,), 'IUIAutomationExpandCollapsePattern.Collapse': (4,),
    'IUIAutomationSelectionItemPattern.Select': (3,), 'IUIAutomationValuePattern.SetValue': (3, c_void_p), 'IUIAutomationRangeValuePattern.SetValue': (3, c_double),
    'IUIAutomationLegacyIAccessiblePattern.Select': (3, c_long), 'IUIAutomationLegacyIAccessiblePattern.DoDefaultAction': (4,), 'IUIAutomationScrollItemPattern.ScrollIntoView': (3,), 'IUIAutomationScrollPattern.SetScrollPercent': (4, c_double, c_double), 'IUIAutomationScrollPattern.get_CurrentHorizontallyScrollable': (9, OUT),
    'IUIAutomationGridPattern.GetItem': (3, c_int, c_int, OUT), 'IUIAutomationGridItemPattern.get_CurrentContainingGrid': (3, OUT), 'IUIAutomationGridItemPattern.get_CurrentRow': (4, OUT), 'IUIAutomationGridItemPattern.get_CurrentColumn': (5, OUT),
    'IUIAutomationItemContainerPattern.FindItemByProperty': (3, c_void_p, c_int, VARIANT, OUT), 'IUIAutomationVirtualizedItemPattern.Realize': (3,),
    'IUIAutomationTextPattern.get_DocumentRange': (7, OUT), 'IUIAutomationTextRange.GetText': (12, c_int, OUT), 'IUIAutomationTextRange.Clone': (3, OUT), 'IUIAutomationTextRange.FindText': (8, c_void_p, c_int, c_int, OUT),
    'IUIAutomationTextRange.MoveEndpointByRange': (15, c_int, c_void_p, c_int), 'IUIAutomationTextRange.Select': (16,), 'IUIAutomationTextRange.ScrollIntoView': (19, c_int)}

def _guid(s):  # the first three groups are numbers, so their bytes stand the other way round
    a, b, c, d, e = s.split('-'); return (c_ubyte * 16)(*bytes.fromhex(a)[::-1], *bytes.fromhex(b)[::-1], *bytes.fromhex(c)[::-1], *bytes.fromhex(d + e))
_bound = {}
def _bind(table, name, kind=WINFUNCTYPE):  # every COM object begins with the address of a table that holds the addresses of its methods
    slot, *types = METHOD[name]; return kind(c_long, c_void_p, *types)(c_void_p.from_address(table + slot * sizeof(c_void_p)).value)
def _call(name, this, *args):
    table = c_void_p.from_address(this).value; f = _bound.get((table, name)) or _bound.setdefault((table, name), _bind(table, name)); return f(this, *args)
def _get(name, this, *args):  # the object a method hands out; None when there is none
    out = c_void_p(); _check(_call(name, this, *args, byref(out)), name); return out.value
def _drop(*objects):
    for o in objects:
        if o: _call('IUnknown.Release', o)
def _tidy(s): return s if s.isascii() else s.encode('utf-16-le', 'surrogatepass').decode('utf-16-le', 'replace')  # half of a sign can be neither printed nor stored
def _string(p):  # a text that Windows allocated for us: its length in bytes stands before it
    if not p: return ''
    s = _tidy(wstring_at(p, c_uint.from_address(p - 4).value >> 1)); _free(p); return s
def _bstr(s): b = create_unicode_buffer(s); return oleaut32.SysAllocStringLen(b, len(b) - 1)  # and one the other way round

GONE, NOT_ENABLED, NOT_SUPPORTED, DENIED, BAD_ARGUMENT = 0x80040201, 0x80040200, 0x80040204, 0x80070005, 0x80070057
CODES = {0x80131505: 'TIMEOUT', 0x800705B4: 'TIMEOUT', GONE: 'STALE_REF', DENIED: 'PERM_DENIED', BAD_ARGUMENT: 'INVALID_ARGS', NOT_SUPPORTED: 'ACTION_NOT_SUPPORTED', 0x80070578: 'WINDOW_NOT_FOUND',
         **dict.fromkeys((0x80010105, 0x80010108, 0x800706BA, 0x800706BE, 0x8000FFFF), 'APP_UNRESPONSIVE')}  # everything else is ACTION_FAILED
SAYS = {'TIMEOUT': 'the program did not answer in time', 'STALE_REF': 'that control is gone, look again', 'PERM_DENIED': 'Windows does not allow it', 'APP_UNRESPONSIVE': 'the program does not answer',
        'WINDOW_NOT_FOUND': 'that window is closed', 'ACTION_NOT_SUPPORTED': 'that control cannot do this'}
def _failed(hr, where, sent=False):
    hr &= 0xffffffff; code = CODES.get(hr, 'ACTION_FAILED'); certain = hr in (GONE, NOT_ENABLED, NOT_SUPPORTED, DENIED, BAD_ARGUMENT)  # refused before the program did anything
    return Eyes(code, f'{"that control is switched off" if hr == NOT_ENABLED else SAYS.get(code, "Windows could not do it")} ({where}, 0x{hr:08X})', sent and not certain)
def _check(hr, where):
    if hr < 0: raise _failed(hr, where)


# ---- the worker: one thread of our own asks all the questions, in the COM apartment that waits for no window messages
class Job:
    def __init__(self, work, undo): self.work, self.undo, self.lock, self.ready, self.left = work, undo, threading.Lock(), threading.Event(), False; self.result = self.error = None
    def run(self, worker):
        try: r, e = self.work(worker), None
        except Exception as x: r, e = None, x
        with self.lock: self.result, self.error, late = r, e, self.left; self.ready.set()
        if late and self.undo and r is not None: self.undo(r)  # nobody waits for it any more: give back what it holds

class Worker(threading.Thread):
    def __init__(self): super().__init__(name='eyes', daemon=True); self.jobs, self.uia, self.patience, self.questions = SimpleQueue(), None, None, {}; self.start()
    def run(self):
        ole32.CoInitializeEx(None, 0)
        try: ole32.CoIncrementMTAUsage(byref(c_void_p()))  # the apartment outlives this thread, and with it the controls remembered below
        except AttributeError: pass
        while job := self.jobs.get():
            job.run(self)
            while _trash: _drop(_trash.pop())  # after the answer is out, so nobody waits for it
        _drop(*self.questions.values(), self.uia)
    def client(self, secs):
        """UI Automation with its patience set: two seconds at most to reach a program, SECS for its answer."""
        if not self.uia:
            p = c_void_p(); _check(ole32.CoCreateInstance(byref(_guid(CLIENT)), None, 1, byref(_guid(INTERFACE['IUIAutomation2'])), byref(p)), 'CoCreateInstance')
            _call('IUIAutomation2.put_AutoSetFocus', p.value, 0); self.uia = p.value  # otherwise every press would bring the program to the front
            _drop(_get('IUIAutomation.GetRootElement', self.uia))  # the first call of all sets up a lot, 20 ms: better here, where it can pass unnoticed
        ms = max(int(secs * 20) * 50, 50)
        if ms != self.patience: _call('IUIAutomation2.put_ConnectionTimeout', self.uia, min(ms, 2000)); _call('IUIAutomation2.put_TransactionTimeout', self.uia, ms); self.patience = ms
        return self.uia
    def question(self, scope, view='all', full=False):
        """What to fetch along with every element, put together once: how far, which elements, which properties."""
        if q := self.questions.get((scope, view, full)): return q
        q = _get('IUIAutomation.CreateCacheRequest', self.uia)
        for name, number in (PROPERTY | SLOW if full else PROPERTY).items(): _check(_call('IUIAutomationCacheRequest.AddProperty', q, number), name)
        _check(_call('IUIAutomationCacheRequest.put_TreeScope', q, scope), 'TreeScope'); c = self.filter(view)
        _check(_call('IUIAutomationCacheRequest.put_TreeFilter', q, c), 'TreeFilter'); _drop(c); self.questions[scope, view, full] = q; return q
    def filter(self, view):
        if view == 'control': return _get('IUIAutomation.get_ControlViewCondition', self.uia)
        if view == 'screen': return self.where('IsOffscreen', False)
        if view == 'all': return _get('IUIAutomation.get_RawViewCondition', self.uia)
        # useful: has a name, or is of a type that is used, or offers something. The program tries them in this order until one is true
        nameless = self.where('Name', ''); named = _get('IUIAutomation.CreateNotCondition', self.uia, nameless); _drop(nameless)
        clue = self.where('HelpText', ''); clued = _get('IUIAutomation.CreateNotCondition', self.uia, clue); _drop(clue)
        return self.join('Or', named, *(self.where('ControlType', k) for k in (BUTTON, LINK, LISTITEM, EDIT, TABITEM, MENUITEM, CHECKBOX, COMBOBOX, RADIO, TREEITEM, SPLITBUTTON, SPINNER, SLIDER)),
                         *(self.where(f'Is{k}PatternAvailable', True) for k in ('Scroll', 'Invoke', 'Selection', 'Value', 'ExpandCollapse', 'Toggle', 'SelectionItem', 'RangeValue', 'ItemContainer')),
                         clued, *([d] if (d := self.where('FullDescription', ' ', SUBSTRING)) else []))  # a description of several words. That it is not empty cannot be asked: most controls have none at all, which is not the same
    def where(self, name, value, flags=0):  # the condition that a property has this value
        v = VARIANT(BOOL, value=0xffff * value) if isinstance(value, bool) else VARIANT(INT, value=value) if isinstance(value, int) else VARIANT(TEXT, value=_bstr(value))
        try: return _get('IUIAutomation.CreatePropertyConditionEx', self.uia, NUMBER[name], v, flags)
        except Eyes:
            if not flags: raise  # an older Windows does not know this flag
        finally: oleaut32.VariantClear(byref(v))
    def join(self, how, *parts):
        try: return _get(f'IUIAutomation.Create{how}ConditionFromNativeArray', self.uia, (c_void_p * len(parts))(*parts), len(parts))
        finally: _drop(*parts)

LEFT = object()  # the answer when nobody waited for the end
ASIDE = [lambda f, *a: f(*a)]; WHO = [lambda: 0]  # what others may do while an answer is waited for, and who asks: several at the same time have a worker each
_workers, _guard, _open, _trash = {}, threading.RLock(), {}, []  # OPEN: questions about a window that it has not answered yet. TRASH: elements to give back
def _ask(work, secs, undo=None, enough=None, about=None):
    """Have the worker do it and wait for SECS at most. A worker that is stuck in a program is left behind, and the next question gets a new one.
    ENOUGH is asked now and then while it takes long; when it says yes the waiting is over too.
    ABOUT is the window that is only read: while it owes an answer it is not asked again, or the questions would pile up in a program that is busy anyway."""
    end = time.monotonic() + secs; owed = _open.pop(about, None); me = WHO[0](); lent = ASIDE[0] if about and about != 'focused' else lambda f, *a: f(*a)  # what a window holds can be read while others act. Where the cursor is cannot
    if owed and not lent(owed.ready.wait, secs): _open[about] = owed; return LEFT
    with _guard:
        if not _workers.get(me) or not _workers[me].is_alive(): _workers[me] = Worker()
        w, job = _workers[me], Job(work, undo); w.jobs.put(job)
    left = lambda: max(end - time.monotonic(), 0); done = job.ready.wait(min(left(), .12) if enough else .008) or not enough and lent(job.ready.wait, left())  # most answers come at once
    while not done and enough and left() and not enough(): done = job.ready.wait(min(left(), .04))
    with job.lock:
        if job.ready.is_set():
            if job.error: raise job.error
            return job.result
        job.left = True
    with _guard:
        if _workers.get(me) is w: del _workers[me]
        if about: _open[about] = job
        w.jobs.put(None); return LEFT  # it ends by itself once the program answers

def get_ready():
    """Starts UI Automation in the background, some 30 ms of work. Call it as early as possible; windows() does so too."""
    with _guard:
        if not _workers: _workers[WHO[0]()] = w = Worker(); w.jobs.put(Job(lambda w: w.client(4) and [w.question(SUBTREE, v) for v in ('all', 'useful')], None))


# ---- reading one control. The rules are those of agent-desktop (crates/windows/src/tree: roles, states, actions, name_evidence)
ROLE = dict(zip(range(50000, 50041), ('button group checkbox combobox textfield link image option list menu menu menuitem progressbar radiobutton scrollbar slider incrementor status tablist tab '
    'statictext toolbar tooltip outline treeitem unknown group handle grid row document menubutton window group group column table group separator group toolbar').split()))
BUTTON, CHECKBOX, COMBOBOX, EDIT, LINK, LISTITEM, LIST, MENUITEM, RADIO, SLIDER, SPINNER, TABITEM, TREEITEM, CUSTOM, DATAITEM, DOCUMENT, SPLITBUTTON, WINDOW, PANE = (
    50000, 50002, 50003, 50004, 50005, 50007, 50008, 50011, 50013, 50015, 50016, 50019, 50024, 50025, 50029, 50030, 50031, 50032, 50033)
INTERACTIVE = {'button', 'cell', 'checkbox', 'combobox', 'incrementor', 'link', 'listbox', 'menubutton', 'menuitem', 'option', 'radiobutton', 'slider', 'switch', 'tab', 'textfield', 'treeitem'}
CHECKABLE = {'checkbox', 'switch', 'radiobutton'}
LONGEST = 2048  # a longer name or value is cut here; agent-desktop leaves it out, and then a full field looks empty
# Every answer costs a microsecond and there may be thousands of controls, so a control is only asked for what its type can have. The types that are
# never switched or chosen; that hold no list; that never open; that have a number; that may be a grid
NOT_CHOSEN = {50004, 50005, 50008, 50009, 50010, 50012, 50014, 50015, 50017, 50018, 50020, 50021, 50022, 50023, 50027, 50028, 50030, 50032, 50033, 50034, 50036, 50037, 50038}
NO_LIST = {50000, 50002, 50004, 50005, 50006, 50007, 50011, 50012, 50013, 50014, 50015, 50017, 50019, 50020, 50022, 50024, 50027, 50029, 50030, 50031, 50035, 50037, 50038}
NEVER_OPEN = {50012, 50014, 50015, 50017, 50020, 50022, 50027, 50037, 50038}
WITH_NUMBER = {50004, 50012, 50014, 50015, 50016, 50025, 50027}
MAYBE_GRID = {50001, 50008, 50023, 50025, 50028, 50036}

def _number(x):  # 30.0 is written 30, as agent-desktop does
    if x != x or x in (float('inf'), float('-inf')): return ''
    return str(int(x)) if x == int(x) else repr(x) if 'e' not in repr(x) else f'{x:.17f}'.rstrip('0')

def _reader(table, full=False, everything=True, asleep=False):
    """A function that turns one cached element into a node. The answers are in our own memory by now, so these calls keep the interpreter's lock: that is quicker."""
    num, box, var, wide = c_int(), RECT(), VARIANT(), c_wchar_p(); at_num, at_box, at_var, at_wide = byref(num), byref(box), byref(var), byref(wide)
    where, var_real, var_wide = c_void_p.from_buffer(wide), c_double.from_buffer(var, 8), c_wchar_p.from_buffer(var, 8)  # other ways to look at the same memory
    f = lambda name: _bind(table, 'IUIAutomationElement.' + name, PYFUNCTYPE)
    get, get_ex, get_box, get_label = f('GetCachedPropertyValue'), f('GetCachedPropertyValueEx'), f('get_CachedBoundingRectangle'), f('get_CachedLabeledBy')
    get_type, get_name, get_id, get_class = f('get_CachedControlType'), f('get_CachedName'), f('get_CachedAutomationId'), f('get_CachedClassName')
    enabled, offscreen, focus, focusable, password, required = (f('get_Cached' + k) for k in ('IsEnabled', 'IsOffscreen', 'HasKeyboardFocus', 'IsKeyboardFocusable', 'IsPassword', 'IsRequiredForForm'))
    TOGGLED, EXPANDED, CHOSEN, MANY, READONLY, RANGE_READONLY, MODAL, VALUE, RANGE = (NUMBER[k] for k in ('ToggleToggleState', 'ExpandCollapseExpandCollapseState', 'SelectionItemIsSelected',
        'SelectionCanSelectMultiple', 'ValueIsReadOnly', 'RangeValueIsReadOnly', 'WindowIsModal', 'ValueValue', 'RangeValueValue'))
    INVOKE, SCROLL, SCROLLITEM, HOLDS_ITEMS, GRID, GRIDITEM, TABLEITEM, TEXTS = (NUMBER[f'Is{k}PatternAvailable'] for k in ('Invoke', 'Scroll', 'ScrollItem', 'ItemContainer', 'Grid', 'GridItem', 'TableItem', 'Text'))

    def yes(f, e): return f(e, at_num) >= 0 and num.value != 0
    def text(f, e):
        where.value = None; f(e, at_wide); p = where.value
        if not p: return ''
        s = wide.value; _free(p); return s if s.isascii() else _tidy(s)
    def answer():  # what is in VAR
        k = var.kind
        if k == BOOL: return var.value & 0xffff != 0
        if k == INT: return c_int(var.value & 0xffffffff).value
        if k == REAL: return var_real.value
        if k == TEXT and var.value: s = var_wide.value; _free(var.value); return s if s.isascii() else _tidy(s)
        if k and k != TEXT: oleaut32.VariantClear(at_var)
    def ask(prop, e): return answer() if get(e, prop, at_var) >= 0 else None
    def state(prop, e): return answer() if get_ex(e, prop, 1, at_var) >= 0 else None  # None when the control lacks the pattern this belongs to; Windows would make up a default
    def label(e):  # the text of another control that names this one. What that one says did not come along, so it is asked now; few controls need it
        where.value = None; get_label(e, at_wide); other = where.value
        if not other: return ''
        try:
            if _call('IUIAutomationElement.get_CurrentIsPassword', other, at_num) < 0 or num.value: return ''
            where.value = None; return _string(where.value) if _call('IUIAutomationElement.get_CurrentName', other, at_wide) >= 0 else ''
        finally: _drop(other)
    def first(e, *props): return next((t for p in props if (t := ask(NUMBER[p], e) or '').strip()), '')

    def read(e):
        """(node, can it be chosen, does it hold a list, does it want its row) of a cached element. The node is None for layout that nobody needs."""
        get_type(e, at_num); kind = num.value; can_focus = yes(focusable, e)
        toggle, chosen = (None, None) if kind in NOT_CHOSEN else (state(TOGGLED, e), state(CHOSEN, e))
        expand = None if kind in NEVER_OPEN else state(EXPANDED, e); many = None if kind in NO_LIST else state(MANY, e)
        readonly = state(READONLY, e); range_readonly = state(RANGE_READONLY, e) if kind in WITH_NUMBER else None
        modal = state(MODAL, e) if kind in (WINDOW, PANE) else None; invoke = ask(INVOKE, e); scroll = ask(SCROLL, e)
        secret = (readonly is not None or kind in (EDIT, DOCUMENT)) and yes(password, e)
        # its role: the type, made more exact by what it can do
        role = ROLE.get(kind, 'unknown'); cell = None
        if kind == BUTTON: role = 'switch' if toggle is not None else 'menubutton' if expand is not None else role
        elif kind == LIST: role = 'listbox' if many is not None else role
        elif kind in (CUSTOM, DATAITEM): cell = ask(GRIDITEM, e); role = 'cell' if cell or ask(TABLEITEM, e) else role
        elif kind == DOCUMENT: role = 'textfield' if readonly is False else role
        elif kind == PANE: role = 'dialog' if modal is not None or ask(NUMBER['IsDialog'], e) else role
        # its name: its own, else that of its label, else its description. A password field tells nothing
        name = '' if secret else text(get_name, e)
        if not name or name.isspace():
            name = label(e)
            if not name.strip() and not secret: name = first(e, 'FullDescription', 'HelpText')
        value = '' if secret or readonly is None else ask(VALUE, e) or ''
        if not value and range_readonly is not None and not secret: x = ask(RANGE, e); value = _number(x) if isinstance(x, float) else ''
        # what can be done with it, in the order of agent-desktop
        if full: pressable = not secret and bool(first(e, 'LegacyIAccessibleDefaultAction')); old = ask(NUMBER['LegacyIAccessibleState'], e) or 0
        else:  # what the old interface answers in the programs tried: whatever is switched, opened or chosen has a default action, but for a leaf of an outline
            pressable = toggle is not None or kind == LISTITEM or (expand in (0, 1) if kind == TREEITEM else expand is not None or chosen is not None); old = 0x40000000 if kind == MENUITEM and expand is not None else 0
        can = []; do = can.append; writable = readonly is False
        if invoke: do('Click')
        if toggle is not None: do('Toggle')
        if expand is not None: do('Expand'); do('Collapse')
        if chosen is not None or many is not None or kind == COMBOBOX or kind not in NO_LIST and ask(HOLDS_ITEMS, e): do('Select')
        if writable: do('SetValue')
        if not secret and (writable or can_focus and not readonly and ask(TEXTS, e)): do('TypeText')
        if range_readonly is False and not writable: do('SetValue')
        if scroll: do('Scroll')
        useful = bool(can) or pressable or role in INTERACTIVE  # it gets a reference. Being scrolled to or getting the keyboard does not count: nearly everything can
        if not (useful or everything or value or name.strip()): return None, chosen is not None, many is not None, False
        if (useful or everything) and ask(SCROLLITEM, e): do('ScrollTo')
        if pressable and not invoke: do('Click')
        if can_focus: do('SetFocus')
        states = []; add = states.append
        if enabled(e, at_num) >= 0 and not num.value: add('disabled')
        if secret: add('secure')
        if asleep or yes(offscreen, e): add('offscreen')
        if yes(focus, e): add('focused')
        if can_focus and yes(required, e): add('required')
        if toggle and role in CHECKABLE: add('checked' if toggle == 1 else 'indeterminate')
        if expand in (0, 1): add('expanded' if expand else 'collapsed')
        if chosen: add('selected')
        if chosen and role == 'radiobutton' and 'checked' not in states: add('checked')
        if readonly: add('readonly')
        if many: add('multiselectable')
        if modal: add('modal')
        if old & 8 and role == 'button': add('pressed')
        if old & 0x40000000: add('haspopup')
        if old & 0x800: add('busy')
        cls = text(get_class, e); get_box(e, at_box)
        if value[-1:] == '\r' and cls[:8].lower() == 'richedit': value = value[:-1]  # rich text always ends with a paragraph mark that nobody typed
        told = role in WITH_KEYS and len(name) < 200 and ('+' in name or role == 'menuitem') and KEYS_BEHIND.match(name)  # "Save as... Ctrl+Shift+S": some write the keys into the name
        if told and re.search(r'(?i)(?<!\w)(send|insert|press|hold|hit|with|by|via|use|using|mit|senden|dr\u00fccken|avec|con)$', told[1]): told = None  # "Send Ctrl+Alt+Del": there the keys are what it is about
        if told: name = told[1]
        node = {'ref_id': '' if useful else None, 'role': role, 'name': name[:LONGEST] or None, 'value': value[:LONGEST] or None, 'states': states, 'bounds': _box(box),
                'available_actions': can, 'aid': text(get_id, e) or None, 'cls': cls}
        if not useful and role == 'group' and can_focus and node['name'] and 12 <= box.bottom - box.top <= 64 and box.right - box.left >= 40 and ask(30020, e): node['own'] = True  # a small window of its own that takes the keyboard and that Windows knows nothing else about: mostly a drop-down list of the program's own making
        if full and kind in WITH_NUMBER: node['most'] = m if (m := state(NUMBER['RangeValueMaximum'], e)) == m else None  # Firefox answers with no number at all (nan)
        if full: node['keys'], node['letters'] = first(e, 'AcceleratorKey') or (told and not told[2].startswith('Alt+') and told[2] or None), first(e, 'AccessKey') or (told and told[2].startswith('Alt+') and told[2] or None)  # the shortcut, and the letters that lead there from alt on
        row = role in INTERACTIVE and 'Click' not in can and kind not in NEVER_OPEN and (ask(GRIDITEM, e) if cell is None else cell)
        return node, chosen is not None, many is not None or kind in MAYBE_GRID and bool(ask(GRID, e)), bool(row)
    read.ask, read.state, read.first, read.kind = ask, state, first, lambda e: num.value if get_type(e, at_num) >= 0 else 0
    return read


# ---- reading a whole window
class Nodes(list):
    took = 0  # seconds of work that the reading needed
    cut = ''  # 'limit' or 'time' when there is more than what was read
    strays = False  # it led out into other windows, which were left out
STRAYS = {}  # windows whose tree leads out into others: a side panel of PowerPoint holds all the windows of the screen that way. They are read level by level, which stops at the border. (program, how the window is built): [whether that way is to be taken, how long the other way took, whether that is proven, since when]. Mere slowness may have other reasons: such a guess holds for a minute, and is not written down
def _built(h): return _program(_hosted(h) or _pid(h)).lower(), tuple(_class(k) for k in _parts(h))  # once a panel has come or gone it is another tree
def _by_level(h):
    v = STRAYS.get(k := _built(h)) if STRAYS else None
    if v and v[0] and not v[2] and time.monotonic() - v[3] > 60: STRAYS.pop(k, None); return False
    return bool(v and v[0])
def _leaks(h, took=9, sure=False):  # from now on this one is read level by level
    k = _built(h); was = STRAYS.get(k, [False, 9, False, 0]); STRAYS[k] = [True, took if not was[0] else was[1], sure or was[0] and was[2], time.monotonic()]
    if len(STRAYS) > 60: STRAYS.pop(next(iter(STRAYS)))
    if STRAYS[k][2] and not (was[0] and was[2]): _noted()
def _slower(h, took):  # does the whole in one go need much longer than that, now that the program has time? One slow moment proves nothing. Never asked of a program that may freeze over it
    if (app := _program(_pid(h)).lower()) in FREEZES or app in CAREFUL: return False
    most = min(max(2 * took, .5), 1.2); t = time.monotonic()
    def work(w): w.client(most - .1); _drop(_get('IUIAutomation.ElementFromHandleBuildCache', w.uia, h, w.question(SUBTREE, 'all'))); return 1
    try: r = _ask(work, most, about=h)
    except Eyes: return True
    if r is LEFT: _open.pop(h, None); return True
    return time.monotonic() - t > 2 * took
def _shown_inside(top, home):  # a page that HOME shows in a side panel. A browser of its own draws it, in a window that belongs to nobody and lies exactly over the place HOME has kept for it
    if not _class(top).startswith('Chrome_WidgetWin') or user32.GetWindowLongW(top, -16) & 0xC00000 == 0xC00000: return False
    a, hit, k = _rect(top), [], home
    def there(c): b = _rect(c); return _class(c).startswith('Chrome_WidgetWin') and user32.IsWindowVisible(c) and max(abs(a.left - b.left), abs(a.top - b.top), abs(a.right - b.right), abs(a.bottom - b.bottom)) < 6
    def child(c, _):
        if there(c): hit.append(c)
        return not hit
    user32.EnumChildWindows(home, EACH(child), None)
    while hit and (k := user32.GetWindow(k, 3)) and k != top:  # two documents of the same size and place, both with such a panel: the page that lies directly over HOME is the one
        if there(k): return False
    return bool(hit)
def _belongs(k, home, pid):  # is the window K a part of the window HOME, or was it called up by it?
    top = user32.GetAncestor(k, 2) or k
    for _ in range(9):
        if top == home: return True
        up = user32.GetWindow(top, 4)
        if not up: break
        top = user32.GetAncestor(up, 2) or up
    return _pid(top) == pid and user32.GetWindowLongW(top, -16) & 0xC00000 != 0xC00000 or _shown_inside(top, home)  # a list that has dropped down has no title bar and says of nobody that it is his
def _border(h):  # says of a window handle whether it lies outside of H
    home, pid, fine, far = user32.GetAncestor(h, 2) or h, _pid(h), {h}, set()
    def outside(k):
        if k in fine or k in far: return k in far
        (fine if not user32.IsWindow(k) or _belongs(k, home, pid) else far).add(k); return k in far
    return outside

def _covered(h):  # a browser in which several pages are awake at once, each for an agent of its own: each is a window, and the first of them covers the others. What stands in those nobody can see, and a press there would go to a page that is not meant
    seen, out = [], set(); both = lambda a, b: max(min(a['x'] + a['width'], b['x'] + b['width']) - max(a['x'], b['x']), 0) * max(min(a['y'] + a['height'], b['y'] + b['height']) - max(a['y'], b['y']), 0)
    def child(c, _):
        if _class(c) == 'Chrome_RenderWidgetHostHWND' and user32.IsWindowVisible(c) and min((r := _box(_rect(c)))['width'], r['height']) > 150:  # what is smaller is no page but a button of the browser
            out.add(c & 0xffffffff) if any(both(q, r) > .5 * r['width'] * r['height'] for q in seen) else seen.append(r)
        return True
    if _program(_pid(h)).lower() in ('chrome.exe', 'msedge.exe', 'brave.exe', 'vivaldi.exe', 'opera.exe', 'chromium.exe'): user32.EnumChildWindows(h, EACH(child), None)
    return out
def _walk(root, held, limit, end, ask=None, outside=None, skip=(), **how):
    """The cached tree below ROOT as a flat list in reading order. HELD takes the elements that something can be done with; all others are given back at once."""
    table = c_void_p.from_address(root).value; read = _reader(table, **how); nodes, above = Nodes(), []  # ABOVE: for every element (can be chosen, holds a list, its parent)
    kids, release = _bind(table, 'IUIAutomationElement.GetCachedChildren', PYFUNCTYPE), _bind(table, 'IUnknown.Release', PYFUNCTYPE); size = item = None
    got, n = c_void_p(), c_int(); at_got, at_n = byref(got), byref(n); stack = [(root, 0, None, None)]
    e = None; held_ = True
    try:
        while stack:
            e, depth, up, over = stack.pop(); held_ = False
            if not nodes.cut and nodes and (len(nodes) >= limit or not len(above) & 127 and time.monotonic() > end): nodes.cut = 'limit' if len(nodes) >= limit else 'time'
            if nodes.cut: release(e); continue
            if skip and above and (read.ask(30020, e) or 0) & 0xffffffff in skip: release(e); continue
            if outside and above and (k := read.ask(30020, e)) and outside(k & 0xffffffff): nodes.strays = True; release(e); continue
            node, item_, list_, row = read(e); me = len(above); above.append((item_, list_, over)); held_ = False
            if node:
                node['depth'], node['up'] = depth, up
                if row and _in_row(above, over): node['available_actions'].append('Click')  # a cell that cannot be pressed itself is pressed by choosing its row
                if node['ref_id'] is not None or node.get('own'): held[len(nodes)], held_ = e, True
                nodes.append(node); up, depth = len(nodes) - 1, depth + 1
            got.value = None; some = ask(e, node, at_got) if ask else kids(e, at_got)
            if isinstance(some, list): stack += [(x, depth, up, me) for x in reversed(some)]  # what is to be seen of a very long list
            elif a := got.value:
                if not size: t = c_void_p.from_address(a).value; size, item = _bind(t, 'IUIAutomationElementArray.get_Length', PYFUNCTYPE), _bind(t, 'IUIAutomationElementArray.GetElement', PYFUNCTYPE)
                size(a, at_n)
                for k in range(n.value - 1, -1, -1):  # the first child goes on top, so that it comes next
                    got.value = None; item(a, k, at_got)
                    if got.value: stack.append((got.value, depth, up, me))
                _drop(a)
            if not held_: release(e)
        if some := [i for i in held if nodes[i].get('own')]:
            ups = {n['up'] for n in nodes}
            for i in some:
                if i in ups: del nodes[i]['own']; _drop(held.pop(i))  # it only holds others
    except BaseException: _drop(*(x[0] for x in stack), *held.values(), None if held_ else e); held.clear(); raise
    return nodes
def _in_row(above, over):  # within six levels there is something that can be chosen, and above that a list or a grid
    seen = False
    for _ in range(6):
        if over is None: return False
        chosen, holds, over = above[over]
        if seen and holds: return True
        seen = seen or chosen
    return False

def _hollow(nodes):
    """Chromium and Electron build the tree of a page only once somebody asks, and answer meanwhile with a page that has no name, no address and no size. One that is really blank has an address."""
    pages = [n for n in nodes if n['aid'] == 'RootWebArea']; filled = any(a['role'] == 'document' and b['depth'] > a['depth'] for a, b in zip(nodes, nodes[1:]))
    return bool(pages) and not filled and not any(p['name'] or p['value'] or p['bounds']['width'] for p in pages)

# ---- some programs have a control that never stops counting when it is asked what is in it: the program freezes for good. Which one it is, is found out once and never asked again
FREEZES = {'mspaint.exe': ['CustomColorGrid']}  # program: its controls of that kind, by AutomationId or class
CAREFUL = set()  # programs that froze while they were read, as long as it is not known at which control
def _noted(): pass  # pc writes both down here, for the next time and for all programs
AFTER = {'mspaint.exe': ['edit colors', 'editcolorsbutton', 'editcolors']}; PRESSED = ['']  # what was pressed when such a control came up, by name or AutomationId, and what was pressed last. '' when that is not known
OURS = [lambda: False]  # was the last input ours? Then nobody else can have opened anything
SAFE = [False]  # whoever knows that the last click has opened nothing sets this: then the quick reading is used at once
class LASTINPUT(ctypes.Structure): _fields_ = [('size', c_uint), ('at', c_uint)]
def _since_input(): i = LASTINPUT(8); return ((kernel32.GetTickCount() - i.at) & 0xffffffff) / 1000 if user32.GetLastInputInfo(byref(i)) else 9
def _touchy(w, h, app):  # must this window be read level by level? The search stops at the control that is meant and does not look into it
    if app in CAREFUL: return True
    if app not in FREEZES: return False
    if app in AFTER and PRESSED[0] and not any(x and x in AFTER[app] for x in PRESSED) and OURS[0](): return False
    if not SAFE[0] and _since_input() < .7 and (not PRESSED[0] or app not in AFTER or any(x and x in AFTER[app] for x in PRESSED)): return True  # something may be opening in this very moment: looked for now it is not there yet, and it is when the reading gets to it
    root = _get('IUIAutomation.ElementFromHandle', w.uia, h); c = w.join('Or', *(w.where(k, x) for x in FREEZES[app] for k in ('AutomationId', 'ClassName'))); found = None
    try: found = _get('IUIAutomationElement.FindFirst', root, SUBTREE, c); return bool(found)
    finally: _drop(found, c, root)
COUNT = {'syslistview32': 0x1004, 'listbox': 0x18b, 'systreeview32': 0x1105, 'tlistview': 0x1004, 'ttreeview': 0x1105}  # the question how many are in such a list
def _counts(cls): c = (cls or '').lower(); return next((m for k, m in COUNT.items() if k in c), None)  # .NET, Delphi and others put it into a dress of their own: WindowsForms10.SysListView32.app.0.2c44b1e
def _long(h, many=300):  # lists with so many entries that reading them all would keep the program busy for a minute: [(window, where it is)]. Asking for the number takes no time
    out = []
    def child(c, _):
        if (m := _counts(_class(c))) and user32.IsWindowVisible(c):
            n = c_size_t()
            if user32.SendMessageTimeoutW(c, m, 0, None, 2, 150, byref(n)) and (n.value > many or many == 300 and _rows(c)): out.append((c, _box(_rect(c))))  # one that can be asked by message is never read in the usual way: the program would still be at work on that question long after nobody waits for it any more
        return True
    child(h, None); user32.EnumChildWindows(h, EACH(child), None); return out  # H itself may be the list
# ---- the lists of Windows itself (SysListView32, in whatever dress), asked by message: they tell the name of any row in microseconds, whether it can be seen or not. Asked through the interface
# for accessibility the program has to work out everything about every row first: 23 seconds for 259 services on a small server, though only their names were wanted
class _Lent:  # a piece of memory in another program, for messages that hand over more than a number
    def __init__(self, h, size):
        self.at, short = None, c_int(); self.p = kernel32.OpenProcess(0x438, 0, _pid(h))
        if self.p: self.at = kernel32.VirtualAllocEx(self.p, None, size, 0x3000, 4); kernel32.IsWow64Process(self.p, byref(short))
        self.short = bool(short.value)  # a program of 32 bits has shorter addresses
    def __enter__(self): return self
    def __exit__(self, *_):
        if self.at: kernel32.VirtualFreeEx(self.p, self.at, 0, 0x8000)
        if self.p: kernel32.CloseHandle(self.p)
    def put(self, b): return bool(self.at) and bool(kernel32.WriteProcessMemory(self.p, self.at, b, len(b), None))
    def get(self, at, size): b = (c_ubyte * size)(); return bytes(b) if kernel32.ReadProcessMemory(self.p, at, b, size, None) else bytes(size)
def _cells(c, rows, column=0, secs=1.0):  # what stands in that COLUMN of these rows. None when the list does not tell
    rows, many, room, end, out = list(rows), 64, 520, time.monotonic() + secs, []
    with _Lent(c, many * (96 + room)) as m:
        for a in range(0, len(rows), many):
            some = rows[a:a + many]; head = bytearray(many * 96); into = [(m.at or 0) + many * 96 + k * room for k in range(many)]
            for k, i in enumerate(some): struct.pack_into('<IiiIIIi' if m.short else '<IiiII4xQi', head, k * 96, 1, i, column, 0, 0, into[k], room // 2)
            if a and time.monotonic() > end or not m.put(bytes(head) + bytes(many * room)): return None
            for k, i in enumerate(some): _send(c, 0x1073, i, m.at + k * 96, 700)
            heads, texts = m.get(m.at, many * 96), m.get(into[0], many * room)
            for k in range(len(some)):
                p = struct.unpack_from('<I' if m.short else '<Q', heads, k * 96 + (20 if m.short else 24))[0]; b = texts[k * room:(k + 1) * room] if p == into[k] else m.get(p, room)  # a list may point to a text of its own instead of handing it over
                out.append(b.decode('utf-16-le', 'replace').split('\0', 1)[0])
    return out
def _rows(c):  # how many rows it has when it is one of these lists, and long enough to be asked this way. 0 for all others
    if _counts(_class(c)) != 0x1004 or not user32.IsWindowVisible(c): return 0
    try:
        n = _send(c, 0x1004, ms=150)
        return n if 40 < n <= (3000 if user32.GetWindowLongW(c, -16) & 0x1000 else 20000) and not _send(c, 0x1037, ms=150) & 4 else 0  # one that makes up its rows only when it is asked may need long for each; and one with boxes to tick has more to tell than names
    except Eyes: return 0
class _Row(str):
    """What act(), where() and the others take for a row of such a list: the list, its number and its text are enough for all that is done with it."""
    def __new__(cls, name, c, i, text): r = super().__new__(cls, name); r.window, r.i, r.text = c, i, text; return r
    def check(self):
        if not user32.IsWindow(self.window) or _cells(self.window, [self.i]) != [self.text]: raise Eyes('STALE_REF', SAYS['STALE_REF'])
    def box(self, part=2):  # 2: where its name stands, 0: all of it
        with _Lent(self.window, 16) as m:
            if not m.put(struct.pack('<4i', part, 0, 0, 0)) or not _send(self.window, 0x100e, self.i, m.at): raise Eyes('STALE_REF', SAYS['STALE_REF'])
            l, t, r, b = struct.unpack('<4i', m.get(m.at, 16))
        all_, p = RECT(), POINT(0, 0); user32.GetClientRect(self.window, byref(all_)); user32.ClientToScreen(self.window, byref(p)); l, r = max(l, 0), max(min(r, all_.right), max(l, 0))
        return {'x': l + p.x, 'y': t + p.y, 'width': r - l, 'height': b - t}
    def seen(self): b, r = self.box(), _rect(self.window); return b['width'] > 0 and r.top <= b['y'] + 3 and b['y'] + b['height'] <= r.bottom + 3
    def node(self): on = _send(self.window, 0x102c, self.i, 3); return {'ref_id': self, 'role': 'option', 'name': self.text or None, 'value': None, 'states': ['focused'] * bool(on & 1) + ['selected'] * bool(on & 2) + ['offscreen'] * (not self.seen()), 'bounds': self.box(), 'available_actions': ['Click', 'Select', 'ScrollTo', 'SetFocus'], 'aid': None, 'cls': ''}
    def act(self, what):
        self.check()
        if what in ('show', 'press', 'select', 'focus'): _send(self.window, 0x1013, self.i, 0)
        if what == 'back': _send(self.window, 0x1014, -20000, 0)
        if what in ('press', 'select', 'focus'):  # the others are let go of, as after a click
            with _Lent(self.window, 96) as m:
                for i, on in ((-1, 0), (self.i, 3)):
                    if m.put(struct.pack('<IiiII76x', 8, 0, 0, on, 2 | on)): _send(self.window, 0x102b, i, m.at)
        elif what not in ('show', 'back'): raise Eyes('ACTION_NOT_SUPPORTED', SAYS['ACTION_NOT_SUPPORTED'])
        return 'ok'
def _row(h, name):  # the one row of a long list in this window that is called NAME, or None. Not when something else in the window is called that too: then the usual way has to tell them apart
    like = lambda s: re.sub(r'\s+', ' ', str(s)).strip().lower(); q = like(name); kids, m, b = [], user32.GetMenu(h), create_unicode_buffer(200)
    def child(c, _): kids.append(c); return True
    child(h, None); user32.EnumChildWindows(h, EACH(child), None); hits = []; lists = [c for c in kids if _rows(c)]
    if not q or not lists: return None
    for i in range(max(0, min(user32.GetMenuItemCount(m), 40)) if m and not user32.GetWindowLongW(h, -16) & 0x40000000 else 0):
        if user32.GetMenuStringW(m, i, b, 200, 0x400) and like(b.value.replace('&', '').split('\t')[0]) == q: return None
    if any(like(_title(c).replace('&', '')) == q for c in kids if user32.IsWindowVisible(c)): return None
    for c in lists:
        try: hits += [_Row(f'row {c}.{i}', c, i, t) for i, t in enumerate(_cells(c, range(_rows(c))) or []) if like(t) == q]
        except Eyes: continue
    return hits[0] if len(hits) == 1 else None
def _told(c, limit, secs):  # a node for every row. Of the other columns only what is to be seen: what is not may have to be worked out first
    n = min(_rows(c), limit); names = n and _cells(c, range(n), secs=secs); global _count; out = []
    if not names: return None
    head = _send(c, 0x101f); flat = _send(c, 0x108f) == 1; top = _send(c, 0x1027) if flat else 0; last = min(n, top + _send(c, 0x1028) + 1) if flat else n; columns = min(_send(head, 0x1200), 8) if flat and head else 1; more = [_cells(c, range(top, last), k) or [] for k in range(1, columns)]
    with _guard: _count += 1; k = _count
    r = _rect(c); away = {'x': r.left, 'y': r.bottom, 'width': 0, 'height': 0}
    for i, t in enumerate(names):
        row = _Row(f'u{k}.{i}', c, i, t); x = {'ref_id': row, 'role': 'option', 'name': t[:LONGEST] or None, 'value': None, 'states': ['offscreen'], 'bounds': dict(away), 'available_actions': ['Click', 'Select', 'ScrollTo', 'SetFocus'], 'aid': None, 'cls': ''}
        if top <= i < last and (flat or n <= 500): x.update({a: v for a, v in row.node().items() if a in ('states', 'bounds')}, value=', '.join(v if len(v) < 50 else v[:46] + '..' for m in more if i - top < len(m) and (v := m[i - top].strip())) or None)  # one long column must not push the others out of sight
        out.append(x)
    return out
def _titled(c, limit, secs, full):  # such a list as tree() tells it: itself, its titles and its rows
    rows = _told(c, limit, secs)
    if not rows: return None
    def itself(w):
        w.client(1); e = _get('IUIAutomation.ElementFromHandleBuildCache', w.uia, c, w.question(ELEMENT, 'all', full)); held = {}; return _walk(e, held, 1, time.monotonic() + 1, ask=lambda *_: [], full=full, everything=True), held
    r = _ask(itself, 1.2, undo=lambda r: _drop(*r[1].values()), about=c)
    if r is LEFT or not r[0]: return None
    out = _remember(f'list {c}', c, *r); head = _send(c, 0x101f); out[0]['role'] = 'list'
    if head and user32.IsWindowVisible(head):
        try: out.extend({**x, 'depth': 1 + x.get('depth', 0), 'up': 0} for x in tree(head, secs=1) if x['role'] in ('column', 'button', 'cell') and x.get('name'))
        except Eyes: pass
    out.extend({**x, 'depth': 1, 'up': 0} for x in rows); out.cut = 'limit' if _rows(c) > len(rows) else ''; return out
def _in_sight(w, c, q, end):  # the entries of a long list that are to be seen just now, found by asking what lies at each place
    r, b0, out, walker = _rect(c), _box(_rect(c)), [], _get('IUIAutomation.get_RawViewWalker', w.uia); near = lambda a, b: all(abs(a[k] - b[k]) < 5 for k in ('x', 'y', 'width', 'height')); y = r.top + 3; seen = set(); lines = []  # LINES: how many entries stood in each line so far
    def at_(x, y):
        p = c_void_p()
        if _call('IUIAutomation.ElementFromPointBuildCache', w.uia, POINT(int(x), int(y)), q, byref(p)) < 0 or not p.value: return None, None
        e = p.value; read = _reader(c_void_p.from_address(e).value); b = lambda e: (read(e)[0] or {'bounds': {'x': 0, 'y': 0, 'width': 0, 'height': 0}})['bounds']
        if near(b(e), b0) or read.ask(30002, e) != _pid(c): _drop(e); return None, None  # the empty part of the list, or somebody else's window lies over it
        for _ in range(9):  # a cell: the row that it stands in. What does not hang on the list is none of its entries, but a window of the same program that lies over it
            up = c_void_p()
            if _call('IUIAutomationTreeWalker.GetParentElementBuildCache', walker, e, q, byref(up)) < 0 or not up.value: break
            if near(b(up.value), b0): _drop(up.value); return e, b(e)
            _drop(e); e = up.value
        _drop(e); return None, None
    try:
        while y < r.bottom - 3 and len(out) < 150 and time.monotonic() < end - .3:
            x, low, miss, n = r.left + 14, 0, 0, len(out)
            while x < r.right - 4 and not (len(out) > n and lines[:2] == [1, 1]):  # one below the other: nothing stands beside them, and asking there again for each line took ten times as long as the line itself
                e, b = at_(x, y)
                if not e:  # a gap between two entries, or the end of the line
                    miss += 1; x += 20
                    if miss > 12: break
                    continue
                miss = 0; k = b['x'], b['y'], b['width'], b['height']; low = max(low, b['y'] + b['height'] + 2); x = max(x + 8, b['x'] + b['width'] + 5)
                if k in seen or not b['width']: _drop(e)
                else: seen.add(k); out.append(e)
                if b['width'] > .5 * b0['width']: break
            if len(out) > n: lines.append(len(out) - n)
            y = low if low > y else y + 12
        return out
    except BaseException: _drop(*out); raise
    finally: _drop(walker)
def _carefully(w, h, app, held, limit, end, long_=(), **how):  # one question for every control that holds others
    late, more, told = [], [], []; q, every = w.question(ELEMENT, 'all', how.get('full')), _get('IUIAutomation.get_RawViewCondition', w.uia); root = _get('IUIAutomation.ElementFromHandleBuildCache', w.uia, h, q)
    def ask(e, node, out):
        who = [x for x in ((node or {}).get('aid'), (node or {}).get('cls')) if x]
        if set(who) & set(FREEZES.get(app, ())): return
        if time.monotonic() > end: late.append(1); return
        if node and long_ and (c := next((c for c, b in long_ if _counts(node.get('cls')) and all(abs(b[k] - node['bounds'][k]) < 6 for k in b)), None)):
            if x := _told(c, limit, max(.3, end - time.monotonic())): told.append((node, x)); return []
            more.append(1); return _in_sight(w, c, q, end)
        if (hr := _call('IUIAutomationElement.FindAllBuildCache', e, CHILDREN, every, q, out)) < 0 and CODES.get(hr & 0xffffffff) == 'TIMEOUT':
            if who and app in CAREFUL and node.get('depth') and not _comes_back(h): FREEZES.setdefault(app, []).append(who[0]); AFTER.setdefault(app, []).extend(x for x in PRESSED if x); CAREFUL.discard(app); _noted()  # never the window itself, and never a program that is only busy: one that really freezes was brought down by an earlier reading
            raise _failed(hr, 'reading ' + ' '.join(who))
    try:
        r = _walk(root, held, limit, end, ask=ask, **how)
        for node, rows in told: up = next((i for i, x in enumerate(r) if x is node), None); r.extend({**x, 'depth': node['depth'] + 1, 'up': up} for x in rows); r.cut = r.cut or 'limit' * (len(rows) >= limit)
        if not late and r.cut != 'time': CAREFUL.discard(app)  # it went well to the end: nothing here freezes it
        else: r.cut = r.cut or 'time'  # there is more
        if more: r.cut = r.cut or 'limit'
        return r
    finally: _drop(every)
def _comes_back(h, secs=8.0):
    until = time.monotonic() + secs
    while time.monotonic() < until and user32.IsWindow(h):
        if _answers(h): return True
        time.sleep(.2)
    return False
SUSPECT = {}  # programs that stopped answering while they were read, and when
def brought_down(app):  # it never came back and had to be ended: was it the reading? Then the next one goes control by control, to find out which
    if time.monotonic() - SUSPECT.pop(app, -999) < 90: CAREFUL.add(app)
def _froze(h, app):  # it did not answer. Only busy, or did the reading itself bring it to a stop?
    if app in CAREFUL or not app: return
    if not _comes_back(h, 1.5): SUSPECT[app] = time.monotonic()

def _leads_out(h, took=9):  # it could not be read in one go although the program is awake: from now on level by level
    if not user32.IsWindow(h) or not _answers(_core(h)): return False
    _leaks(h, took); return True
def _core(h):  # the window of an app from the Store itself, not the frame around it, which always has time
    child = None
    while child := user32.FindWindowExW(h, child, 'Windows.UI.Core.CoreWindow', None):
        if _pid(child) != _pid(h): return child
    return h
PIECED = {('mmc.exe', 'MMCMainFrame'): {}}  # windows of which one part takes ever so long to say what is in it, while the rest answers at once (the event viewer, many a program with a big table): {(program, class): {class of the part: (how long it took, when that was)}}. The tools of Windows for administrators all live in mmc.exe, and some of them are such
def _bare_class(h): c = _class(h); return c if c[:1] == '#' else re.sub(r'[\da-f]{4,}|\d+', '', c)  # #32770 is a dialog and #32768 a menu
GOOD = set()  # programs whose windows have told all there is in them within a second
ALWAYS = set(PIECED); TRIED = {}  # those of which that is sure; and when the others were last read as a whole all the same: [when, how often]. A program may have been slow only because the whole computer was, and that must not stick to it
def _pieced(h, app):  # is this window read part by part, and what do its parts cost? None for all others, also for the parts themselves and for menus, whose class may be the same
    k = app, _bare_class(h)
    if k not in PIECED or user32.GetAncestor(h, 2) != h or len(_pieces(h)) < 2: return None
    at, n = TRIED.get(k, (0, 0)); now = time.monotonic()
    if k not in ALWAYS and n < 3 and now - at > (3, 60, 600)[n] and not any(c[0] >= 11 for c in PIECED[k].values()): TRIED[k] = now, n + 1; return None
    return PIECED[k]
def _load(): a, b, c = c_ulonglong(), c_ulonglong(), c_ulonglong(); kernel32.GetSystemTimes(byref(a), byref(b), byref(c)); return a.value, b.value + c.value  # of all cores together since the start: how long they had nothing to do, and how long that is in all
def _crowded(was): i, t = _load(); return t > was[1] and i - was[0] < .15 * (t - was[1])  # there was hardly anything left for anybody: how long something took then says nothing about it
def for_good(k): return k in ALWAYS or any(c[0] >= 11 for c in PIECED.get(k, {}).values())  # only that is written down
def _pieces(h):  # the parts of such a window that can be asked on their own. One that fills nearly all of it is taken apart further
    out = []; whole = _rect(h); size = max(1, (whole.right - whole.left) * (whole.bottom - whole.top))
    def go(p, deep):
        for k in _parts(p):
            if not user32.IsWindowVisible(k): continue
            r = _rect(k); a = (r.right - r.left) * (r.bottom - r.top)
            if a < 60: continue
            go(k, deep + 1) if a > .3 * size and deep < 9 and sum((q.right - q.left) * (q.bottom - q.top) for q in (_rect(x) for x in _parts(k) if user32.IsWindowVisible(x))) > .7 * a else out.append(k)  # only when what lies in it fills it: a list with nothing but its row of titles in it has rows of its own
    go(h, 0); return out[:40]
def _free_again(h, secs):  # it was asked too much and still works on that, though its messages are answered. It is free when a tiny question comes back at once
    until = time.monotonic() + secs
    def ping(w): w.client(.25); root = _get('IUIAutomation.ElementFromHandleBuildCache', w.uia, h, w.question(ELEMENT, 'all', False)); _drop(root); return True
    while time.monotonic() < until and user32.IsWindow(h):
        t = time.monotonic()
        try:
            if _ask(ping, .4) is True and time.monotonic() - t < .2: return True
        except Eyes: pass
        time.sleep(.08)
    return False
OWES = {}  # windows that did not answer in time and still work on that question: {window: since when}
def _paid(h, k, secs):  # may it be asked again?
    if h not in OWES: return True
    if not ASIDE[0](_free_again, k, secs): return False
    OWES.pop(h, None); return True
def _too_slow(c): return bool(c) and c[0] > .7 and time.time() - c[1] < (40 if c[0] < 9 else (4, 60, 3600)[max(0, min(int(c[0]) - 9, 2))])  # once it was perhaps only busy: 9 for the first time, 10 for the second, 11 when it is always like that
def _again_slow(cost, k): c, now = cost.get(_bare_class(k)), time.time(); cost[_bare_class(k)] = (min(11, int(c[0]) + (now - c[1] > 60)) if c and c[0] >= 9 else 9), now  # three times in a row within one busy minute count once
BRIDGE, HUSHED = 'Microsoft.UI.Content.PopupWindowSiteBridge', set()  # windows that tell only of their last popup
def _hushed(h, nodes):
    """The File Explorer of Windows 11: once a popup of its own has come up, be it only the explanation under the pointer, the window tells of nothing else, and that stays so when the popup has long gone. The parts of the window still tell
    everything: here they are. None of them when that is not so, or while a menu is open: then it is the menu that counts"""
    hosts = [i for i, n in enumerate(nodes) if n['cls'] == BRIDGE and n['depth'] == 1]
    if not hosts or any('modal' in n['states'] for n in nodes): return []
    of_popup = {j for i in hosts for j in range(i, next((j for j in range(i + 1, len(nodes)) if nodes[j]['depth'] <= 1), len(nodes)))}; parts = _parts(h); size = lambda b: b['width'] * b['height']
    big = max((_box(_rect(k)) for k in parts), key=size, default=None); lies = lambda b: b['width'] and big['x'] <= b['x'] + b['width'] / 2 < big['x'] + big['width'] and big['y'] <= b['y'] + b['height'] / 2 < big['y'] + big['height']
    return [] if not big or any(lies(n['bounds']) for i, n in enumerate(nodes) if n['depth'] and i not in of_popup and n['role'] != 'tooltip') else parts  # what Windows itself explains about the file under the pointer lies there too
def _popup_on(h):  # does the frame of such a popup hang on that window? Asked in a thousandth of a second, when a name was not found there
    if not any(_class(k).startswith('Microsoft.UI.Content.') for k in _parts(h)) or not any(_class(k) == BRIDGE and _pid(k) == _pid(h) for k in _handles()): return False  # the second is there from its first menu on
    def work(w):
        w.client(.4); root = _get('IUIAutomation.ElementFromHandle', w.uia, h); c = w.where('ClassName', BRIDGE); e = None
        try: e = root and _get('IUIAutomationElement.FindFirst', root, CHILDREN, c); return bool(e)
        finally: _drop(e, c, root)
    try: return _ask(work, .5) is True
    except Eyes: return False
def _by_pieces(h, limit, secs, view, full):
    kind = _program(_pid(h)).lower(), _bare_class(h); fresh = kind not in PIECED; cost = PIECED.setdefault(kind, {}); end = time.monotonic() + secs; out = Nodes(); size = lambda k: (r := _rect(k)) and (r.right - r.left) * (r.bottom - r.top)
    if fresh: OWES[h] = time.monotonic()
    for k in sorted(_pieces(h), key=lambda k: (cost.get(_bare_class(k), (.1, 0))[0] if not _rows(k) else 0, size(k))):  # the small ones first: bars with menus and buttons
        if _too_slow(cost.get(_bare_class(k))): out.cut = 'time'; continue  # what stands there is read from the picture
        if not _paid(h, k, min(4, max(.1, end - time.monotonic()))): out.cut = 'time'; break  # it still works on the question before, and none after it would be answered
        left = end - time.monotonic(); t = time.monotonic()
        if left < .06: out.cut = 'time'; break
        try: got = tree(k, limit, min(left, .8 if for_good(kind) else 2), view, full)
        except Eyes as x:
            got = Nodes(); got.cut = 'time'
            if x.code != 'WINDOW_NOT_FOUND': OWES[h] = time.monotonic(); _again_slow(cost, k)
        else: cost[_bare_class(k)] = min(got.took or time.monotonic() - t, 4.9), time.time()  # its own work, not the time in which others had the turn
        n = len(out); out.extend({**x, 'up': x['up'] + n if x.get('up') is not None else None} for x in got); out.cut = out.cut or got.cut; out.strays = getattr(out, 'strays', False) or getattr(got, 'strays', False)
    if not for_good(kind):
        late, soon = (sum(f(c[0]) for c in cost.values()) for f in (lambda s: s >= 9, lambda s: s < .4))
        if not late or soon < 2 * late: PIECED.pop(kind, None); TRIED.pop(kind, None)  # not one part of it is to blame but all of it: the program is at work, or the computer is
    if fresh: _noted()
    return out
def tree(hwnd, limit=4000, secs=4.0, view='useful', full=False):
    """The controls of a window: ref_id, role, name, value, states, bounds, available_actions, depth, aid, cls, up (place of the parent in the list).
    VIEW 'useful' leaves out layout without a name, a value or anything to do with it, as pc always did; 'all' is every element agent-desktop shows;
    'control' and 'screen' are quicker for big pages: without mere decoration, without what is not to be seen just now.
    FULL also asks for the shortcut of each (keys, letters), and the old interface for the states pressed and busy and for every last default action; that takes half as long again.
    The list has .cut = 'limit' or 'time' when there is more."""
    if view not in ('useful', 'all', 'control', 'screen'): raise Eyes('INVALID_ARGS', f'there is no view "{view}"')
    h = _handle(hwnd); start = time.monotonic(); secs = 2 * secs if secs >= 4 and (_program(_pid(h)).lower(), _bare_class(h)) in GOOD else secs; end = start + secs; web, asleep = _class(h).startswith('Chrome_WidgetWin'), bool(user32.IsIconic(h))
    if not web and _rows(h) and (r := _titled(h, limit, secs, full)): return r
    if not web and _pieced(h, _program(_pid(h)).lower()) is not None: return _by_pieces(h, limit, secs, view, full)
    asked = view if web or view != 'useful' else 'all'  # leaving layout out inside the program pays off for web pages; for others it is done here
    load = _load(); app = _program(_pid(h)).lower(); careful, outside = _by_level(h), _border(h); spent = [0]; first = 2.4 if not careful and not web and secs > 3 and _built(h) not in STRAYS and (app, _bare_class(h)) not in GOOD else secs  # a tree that leads out into other windows takes for ever: a window that is not known yet gets a second, and is then read level by level
    skip = _covered(h) if web else (); broken = []
    def look(w):
        w.client(min(end - time.monotonic(), first) - .1); held = {}; long_ = [] if web or asleep else _long(h)
        if careful or long_ or len(broken) > 2 or _touchy(w, h, app): return _carefully(w, h, app, held, limit, end - .05, long_, full=full, everything=view == 'all', asleep=asleep, outside=outside, skip=skip), held  # BROKEN: one control that refuses, and the question for all of them at once is refused. Asked box by box the rest can be read
        root = _get('IUIAutomation.ElementFromHandleBuildCache', w.uia, h, w.question(SUBTREE, asked, full))
        if not root: raise Eyes('WINDOW_NOT_FOUND', 'that window shows nothing')
        return _walk(root, held, limit, end - .05, full=full, everything=view == 'all', asleep=asleep, outside=outside, skip=skip), held
    def work(w):
        for again in (.05, .15, .3, .5, .5, None):  # a program that is just starting or closing refuses now and then, and a browser while it goes from one page to the next
            t = time.monotonic()
            try: r = look(w); spent[0] = time.monotonic() - t; break
            except Eyes as e:
                e.code == 'ACTION_FAILED' and broken.append(1)
                if not again or e.code not in ('ACTION_FAILED', 'APP_UNRESPONSIVE', 'STALE_REF') or time.monotonic() + again > end - .2 or not user32.IsWindow(h): raise
                time.sleep(again)
        pause = .04
        while web and not asleep and time.monotonic() + pause < min(end - .3, start + 2) and _hollow(r[0]): _drop(*r[1].values()); time.sleep(pause); pause *= 1.5; r = look(w)
        return r
    try: r = _ask(work, first, undo=lambda r: _drop(*r[1].values()), about=h)
    except Eyes as e:
        if e.code == 'TIMEOUT' and not web and secs > 2 and len(_pieces(h)) > 1 and _answers(_core(h)): return _by_pieces(h, limit, secs, view, full)
        if e.code in ('ACTION_FAILED', 'TIMEOUT') and not careful and not web and first > 1 and _leads_out(h, first): return tree(hwnd, limit, secs, view, full)
        if e.code == 'TIMEOUT' and first < secs and ASIDE[0](_comes_back, _core(h), end - time.monotonic()): return tree(hwnd, limit, max(end - time.monotonic(), 1), view, full)  # it was only busy for a moment
        if e.code == 'TIMEOUT': _froze(h, app)
        if not user32.IsWindow(h): raise Eyes('WINDOW_NOT_FOUND', SAYS['WINDOW_NOT_FOUND']) from None
        if e.code == 'STALE_REF': raise Eyes('ACTION_FAILED', 'that window is changing too fast to be read') from None  # something in it went away while it was read: the window itself is still there
        raise
    if r is LEFT:
        if not web and secs > 2 and len(_pieces(h)) > 1 and _answers(_core(h)): _open.pop(h, None); return _by_pieces(h, limit, secs, view, full)
        if not careful and not web and first > 1 and _leads_out(h, first): _open.pop(h, None); return tree(hwnd, limit, secs, view, full)  # the program is awake and owes nothing: it is Windows that goes on through all the other windows
        if first < secs and ASIDE[0](_comes_back, _core(h), end - time.monotonic()): _open.pop(h, None); return tree(hwnd, limit, max(end - time.monotonic(), 1), view, full)
        _froze(h, app); raise Eyes('TIMEOUT', f'the program did not answer within {secs:g} s')
    r[0].took = spent[0]
    if user32.GetAncestor(h, 2) == h and not web:
        kind = app, _bare_class(h)
        if r[0].cut == 'time' and secs > 2 and len(_pieces(h)) > 1 and not _crowded(load) and kind not in GOOD:
            if kind not in PIECED: PIECED[kind] = {}; TRIED[kind] = time.monotonic(), 0  # from the next time on part by part
        elif not r[0].cut and spent[0] < 1 and len(r[0]) > 20: GOOD.add(kind)  # it has told everything, and soon: when it takes longer another time it is at work, and has to be waited for
        if not r[0].cut and kind in PIECED and not for_good(kind): PIECED.pop(kind); TRIED.pop(kind, None); _noted()  # all of it, and in time: so it was only that once
    took = spent[0]; k = _built(h); v = STRAYS.get(k)  # without the time that was spent waiting for others
    if r[0].strays: _leaks(h, sure=True)
    elif careful and v and v[0] and took > v[1]: STRAYS.update({k: [False, took, False, time.monotonic()]}) if not v[2] else (STRAYS.pop(k, None), _noted())  # this way is slower still
    elif careful and v and v[0] and not r[0].cut and not v[2]: v[2] = _slower(h, took); _noted() if v[2] else STRAYS.pop(k, None)  # all of it, and sooner than the other way: so that was right
    elif not careful and not web and took > .8 and len(r[0]) < 1500 and _built(h) not in STRAYS and not _crowded(load): _leaks(h, took)  # so few controls and so slow: the next time the other way is tried
    if len(r[0]) < 2 and _rank(_pid(h)) > _rank(kernel32.GetCurrentProcessId()) > 0: raise Eyes('PERM_DENIED', 'that program runs as administrator: its controls can be neither read nor pressed from here')
    r = _remember(h, h, *r); HUSHED.discard(h)
    if not web and (parts := _hushed(h, r)):
        HUSHED.add(h); out = Nodes(); out.cut = r.cut; out.took = r.took
        for got in [*(tree(k, limit, max(end - time.monotonic(), .5), view, full) for k in parts), r]: n = len(out); out.extend({**x, 'up': x['up'] + n if x.get('up') is not None else None} for x in got); out.cut = out.cut or got.cut
        return out
    if not web and not careful: HOLDERS.pop(h, None); HOLDERS[h] = [(n['ref_id'], n['bounds']) for n in sorted((n for n in r if n['ref_id'] and n['role'] in HOLD and 'Select' in n['available_actions']), key=lambda n: -n['bounds']['width'] * n['bounds']['height'])[:6]]; len(HOLDERS) > 12 and HOLDERS.pop(next(iter(HOLDERS)))
    return r


# ---- what was read last, so that act() finds the control behind a reference
_count = 0
class Ref(str):
    """What act() and text_of() take: a name for a control that holds on to the control itself, so it cannot go stale while anybody still has it."""
    def __new__(cls, name, element, window): r = super().__new__(cls, name); r.element, r.window = element, window; return r
    def __del__(self): _trash is not None and _trash.append(self.element)  # nothing is left of it at the very end
def _remember(key, h, nodes, held):
    global _count
    with _guard:
        _count += 1
        for i, e in held.items(): nodes[i]['ref_id'] = Ref(f'u{_count}.{i}', e, h)
    return nodes
def _find(ref):  # (element, its window)
    if not isinstance(ref, Ref): raise Eyes('INVALID_ARGS', f'"{str(ref)[:40]}" is not a reference from tree(), find() or focused()')
    return ref.element, ref.window
def _handle(hwnd):  # 123 or 'w-123'
    n = str(hwnd).removeprefix('w-')
    if not n.isdecimal() or not int(n): raise Eyes('INVALID_ARGS', f'"{str(hwnd)[:40]}" is not a window')
    if not user32.IsWindow(int(n)): raise Eyes('WINDOW_NOT_FOUND', SAYS['WINDOW_NOT_FOUND'])
    if user32.IsHungAppWindow(int(n)): raise Eyes('APP_UNRESPONSIVE', SAYS['APP_UNRESPONSIVE'])
    return int(n)

def _focused(secs=1.0):
    """The control that has the keyboard: a node as in tree(), always with a ref_id, and with pid and hwnd (the window in front). None when nothing has it."""
    h, end = user32.GetForegroundWindow(), time.monotonic() + secs
    if h and user32.IsHungAppWindow(h): raise Eyes('APP_UNRESPONSIVE', SAYS['APP_UNRESPONSIVE'])
    def work(w):
        w.client(end - time.monotonic() - .1); p, n = c_void_p(), c_int(); hr = _call('IUIAutomation.GetFocusedElementBuildCache', w.uia, w.question(ELEMENT, full=True), byref(p))
        if CODES.get(hr & 0xffffffff) == 'TIMEOUT': raise _failed(hr, 'GetFocusedElement')
        if hr < 0 or not p.value: return None
        node = _reader(c_void_p.from_address(p.value).value, full=True)(p.value)[0]; _call('IUIAutomationElement.get_CurrentProcessId', p.value, byref(n))
        node.update(depth=0, up=None, pid=n.value, hwnd=h); return [node], {0: p.value}
    r = _ask(work, secs, undo=lambda r: _drop(*r[1].values()), about='focused')
    if r is LEFT: raise Eyes('TIMEOUT', f'the program did not answer within {secs:g} s')
    return _remember('focused', h, *r)[0] if r else None


# ---- one control, as it is at this moment, and what can be done with it
class Gate:
    """Lets a deed through only while somebody waits for it, and remembers that one went through. Without it a press could still happen after pc was told that it did not."""
    def __init__(self): self.lock, self.shut, self.sent = threading.Lock(), False, False
    def through(self):
        with self.lock:
            if self.shut: raise Eyes('TIMEOUT', 'too late, nobody waits for it any more')
            self.sent = True
    def close(self):
        with self.lock: self.shut = True; return self.sent

def _part(e, name):  # what a control can do beside its own things, or None
    p = c_void_p(); return p.value if _call('IUIAutomationElement.GetCurrentPatternAs', e, PATTERN[name], byref(_guid(INTERFACE[f'IUIAutomation{name}Pattern'])), byref(p)) >= 0 else None
def _made(e, gate):  # an entry of a long list that far() has told of is only a name until it is made
    if p := _part(e, 'VirtualizedItem'):
        gate.through()
        try: _check_sent(_call('IUIAutomationVirtualizedItemPattern.Realize', p), 'Realize')
        finally: _drop(p)
class Hand:
    def __init__(self, worker, element, gate=None, full=True):
        self.w, self.e, self.gate = worker, element, gate; now = _get('IUIAutomationElement.BuildUpdatedCache', element, worker.question(ELEMENT, full=full))
        r = _reader(c_void_p.from_address(now).value); ask, state = (lambda k: r.ask(NUMBER[k], now)), (lambda k: r.state(NUMBER[k], now))
        self.kind, self.name, self.cls, self.enabled, self.secret, self.value, self.invokes = (ask(k) for k in ('ControlType', 'Name', 'ClassName', 'IsEnabled', 'IsPassword', 'ValueValue', 'IsInvokePatternAvailable'))
        self.toggle, self.expand, self.chosen, self.readonly, self.range_readonly = (state(k) for k in ('ToggleToggleState', 'ExpandCollapseExpandCollapseState', 'SelectionItemIsSelected', 'ValueIsReadOnly', 'RangeValueIsReadOnly'))
        self.default = full and bool(r.first(now, 'LegacyIAccessibleDefaultAction')); _drop(now)

    def pattern(self, name):  # the part of the control that can do this, or None
        p = c_void_p(); hr = _call('IUIAutomationElement.GetCurrentPatternAs', self.e, PATTERN[name], byref(_guid(INTERFACE[f'IUIAutomation{name}Pattern'])), byref(p))
        if hr & 0xffffffff != NOT_SUPPORTED: _check(hr, name)
        return p.value
    def do(self, name, method, *args):  # True when the program took it, False when the control cannot do it, so that the next way is tried
        p = self.pattern(name)
        if not p: return False
        self.gate.through()
        try: hr = _call(f'IUIAutomation{name}Pattern.{method}', p, *args) & 0xffffffff
        finally: _drop(p)
        if hr < 0x80000000 or hr == GONE and method in ('Invoke', 'DoDefaultAction'): return True  # the second: what was pressed closed its own window
        if hr == NOT_SUPPORTED or hr == NOT_ENABLED and name == 'LegacyIAccessible' and self.enabled: self.gate.sent = False; return False  # the old interface says "switched off" when it means "cannot"
        raise _failed(hr, f'{name}.{method}', sent=True)
    def cannot(self): return Eyes('ACTION_NOT_SUPPORTED', SAYS['ACTION_NOT_SUPPORTED'])

    def press(self, _=None):
        """In the order of agent-desktop: a button that only opens is opened or closed; entries of lists and outlines are chosen; everything else gets its default action, then Invoke, then what is left."""
        if self.enabled is False: raise Eyes('ACTION_FAILED', 'that control is switched off right now')
        opens = lambda: self.expand in (0, 1) and self.do('ExpandCollapse', 'Collapse' if self.expand else 'Expand')
        ways = [opens] if self.kind == BUTTON and not self.invokes and self.expand in (0, 1) else []
        if self.kind == TABITEM: ways.append(self.turn_page)
        if self.kind == LISTITEM: ways.append(lambda: self.pick_classic(self.name, 3))
        ways.append(self.choose if self.kind in (LISTITEM, TREEITEM) and self.chosen is not None else lambda: self.default and self.do('LegacyIAccessible', 'DoDefaultAction'))
        ways += [lambda: self.invokes and self.do('Invoke', 'Invoke'), lambda: self.toggle is not None and self.do('Toggle', 'Toggle'), lambda: self.chosen is not None and self.choose(), opens, self.choose_row]
        if not any(way() for way in ways): raise self.cannot()
    def set(self, value):
        h = _window(self.e)
        if h and _class(h).lower().startswith(('edit', 'richedit', 'tedit', 'tmemo', 'windowsforms10.edit', 'windowsforms10.richedit')) and not user32.GetWindowLongW(h, -16) & 0x800:
            b = create_unicode_buffer(value.replace('\r\n', '\n').replace('\n', '\r\n')); self.gate.through(); _send(h, 0xB1, 0, -1); _send(h, 0xC2, 1, ctypes.addressof(b), 4000); return
        if self.readonly is False:
            b = _bstr(value)
            try: done = self.do('Value', 'SetValue', b)
            finally: _free(b)
            if done: return
        try: x = float(value)
        except ValueError: x = None
        if x is None or x - x != 0 or self.range_readonly is not False or not self.do('RangeValue', 'SetValue', x): raise self.cannot()
    def focus(self, _=None): self.gate.through(); _check_sent(_call('IUIAutomationElement.SetFocus', self.e), 'SetFocus')
    def show(self, _=None):
        if not self.do('ScrollItem', 'ScrollIntoView'): raise self.cannot()
    def back(self, _=None):  # the list or page it lies in is pushed back to the beginning of its lines, where the names stand
        walker = _get('IUIAutomation.get_RawViewWalker', self.w.uia); e, mine = self.e, False
        try:
            for _ in range(9):
                p, side = c_void_p(), c_int(); _call('IUIAutomationElement.GetCurrentPatternAs', e, PATTERN['Scroll'], byref(_guid(INTERFACE['IUIAutomationScrollPattern'])), byref(p))
                if p.value:
                    try:
                        if _call('IUIAutomationScrollPattern.get_CurrentHorizontallyScrollable', p.value, byref(side)) >= 0 and side.value: self.gate.through(); _check_sent(_call('IUIAutomationScrollPattern.SetScrollPercent', p.value, 0.0, -1.0), 'SetScrollPercent'); return  # -1: up and down it stays where it is
                    finally: _drop(p.value)
                up = _get('IUIAutomationTreeWalker.GetParentElement', walker, e); mine and _drop(e); e, mine = up, True
                if not e: break
        finally: mine and _drop(e); _drop(walker)
        raise self.cannot()
    def expand_(self, _=None): self.turn(1, 'Expand')
    def collapse(self, _=None): self.turn(0, 'Collapse')
    def turn(self, wanted, method):  # nothing to do when it is open or closed already
        if self.expand != wanted and (self.expand in (None, 3) or not self.do('ExpandCollapse', method)): raise self.cannot()

    def select(self, value=None):
        """Without VALUE the entry itself is chosen; with it, the entry of that name in this list or drop-down list."""
        if value is not None and self.pick_classic(value, 0): return
        if value is None or self.chosen is not None and self.name == value:
            if self.kind == TABITEM and self.turn_page() or self.choose(): return
            raise self.cannot()
        opened = self.expand == 0 and self.do('ExpandCollapse', 'Expand'); entry = None; end = time.monotonic() + .8
        both = self.w.join('And', self.w.where('Name', value), self.w.where('IsSelectionItemPatternAvailable', True))
        try:
            while not (entry := _get('IUIAutomationElement.FindFirst', self.e, SUBTREE, both)) and opened and time.monotonic() < end: time.sleep(.04)  # a list that just opened fills up a moment later
            if entry and not Hand(self.w, entry, self.gate).choose(): raise self.cannot()
        finally:
            if opened: self.do('ExpandCollapse', 'Collapse')
            _drop(both, entry)
        if not entry: raise Eyes('ELEMENT_NOT_FOUND', 'that list has no such entry')
    def choose(self): return self.do('SelectionItem', 'Select') or self.do('LegacyIAccessible', 'Select', 2)  # 2: this one only
    def choose_row(self):  # a cell is pressed by choosing the row it stands in
        return any(self.above(6, lambda e: Hand(self.w, e, self.gate, full=False)._row()))
    def _row(self): return self.chosen is not None and self.do('SelectionItem', 'Select')

    def above(self, levels, look):  # what LOOK says of the elements this one lies in, the nearest first
        walker = _get('IUIAutomation.get_RawViewWalker', self.w.uia); e = self.e
        try:
            for _ in range(levels):
                up = _get('IUIAutomationTreeWalker.GetParentElement', walker, e); _drop(e if e != self.e else None); e = up
                if not e: return
                yield look(e)
        finally: _drop(walker, e if e != self.e else None)

    # Two classic controls lie to UI Automation: they show a choice made through it, but do not tell their own program about it. They are asked in their own language
    def turn_page(self):  # a tab: TCM_SETCURFOCUS also turns the page
        for h, tabs in self.above(1, lambda e: (_window(e), _find_all(e, CHILDREN, self.w.where('ControlType', TABITEM)))):
            try:
                same = c_int(); places = [i for i, t in enumerate(tabs) if _call('IUIAutomation.CompareElements', self.w.uia, t, self.e, byref(same)) >= 0 and same.value]
                if len(places) != 1 or 'SysTabControl32' not in _class(h) or _send(h, 0x1304) != len(tabs): return False
                self.gate.through(); _send(h, 0x1330, places[0]); return _send(h, 0x130B) == places[0]
            finally: _drop(*tabs)
        return False
    def pick_classic(self, name, levels):  # an entry of a drop-down list: CB_SETCURSEL, and the message the program expects after a choice
        info = COMBOBOXINFO(size=sizeof(COMBOBOXINFO))
        if not any(h and user32.GetComboBoxInfo(h, byref(info)) for h in ([_window(self.e)] if not levels else self.above(levels, _window))): return False
        h, style = info.combo, user32.GetWindowLongW(info.combo, -16)
        if style & 0x30 and not style & 0x200: return False  # it draws its entries itself and knows no names
        b = create_unicode_buffer(name or ''); i = _send(h, 0x158, -1, ctypes.addressof(b))
        if i < 0: raise Eyes('ELEMENT_NOT_FOUND', 'that list has no such entry')
        self.gate.through()
        if _send(h, 0x14E, i) != i: raise Eyes('ACTION_FAILED', 'the list did not take that entry', True)
        user32.PostMessageW(user32.GetParent(h), 0x111, 1 << 16 | user32.GetDlgCtrlID(h) & 0xffff, h); return True

def _check_sent(hr, where):
    if hr < 0: raise _failed(hr, where, sent=True)
def _window(e): h = c_void_p(); return h.value if _call('IUIAutomationElement.get_CurrentNativeWindowHandle', e, byref(h)) >= 0 else None
def _find_all(e, scope, condition):
    try: a = _get('IUIAutomationElement.FindAll', e, scope, condition)
    finally: _drop(condition)
    if not a: return []
    n = c_int(); _call('IUIAutomationElementArray.get_Length', a, byref(n)); found = [_get('IUIAutomationElementArray.GetElement', a, i) for i in range(n.value)]; _drop(a); return found
def _send(h, message, w=0, l=None, ms=1000):  # a message to a control, with an end to the waiting
    answer = c_size_t()
    if not user32.SendMessageTimeoutW(h, message, w & (1 << 8 * sizeof(c_size_t)) - 1, l, 2, ms, byref(answer)): raise Eyes('APP_UNRESPONSIVE', SAYS['APP_UNRESPONSIVE'], True)
    return c_ssize_t(answer.value).value
def _answers(h):
    try: _send(h, 0, ms=100); return True
    except Eyes: return False

def act(ref_id, what, value=None, secs=2.0):
    """press, set (needs VALUE), focus, select (with VALUE: the entry of that name), expand, collapse, show, back (to the beginning of the lines, in a list that was pushed aside). 'ok' once the program took it, or an Eyes error.
    'ok' is not yet proof that anything happened: look at the result, with text_of() after 'set'."""
    way = {'press': Hand.press, 'set': Hand.set, 'focus': Hand.focus, 'select': Hand.select, 'expand': Hand.expand_, 'collapse': Hand.collapse, 'show': Hand.show, 'back': Hand.back}.get(what)
    if not way: raise Eyes('INVALID_ARGS', f'"{str(what)[:40]}" is not something to do: press set focus select expand collapse show back')
    if what == 'set' and value is None: raise Eyes('INVALID_ARGS', 'set needs a value')
    if value is not None and what not in ('set', 'select'): raise Eyes('INVALID_ARGS', f'{what} takes no value')
    if isinstance(ref_id, _Row): return ref_id.act(what)
    e, h = _find(ref_id); end = time.monotonic() + secs; gate = Gate(); value = None if value is None else str(value)
    if '\0' in (value or ''): raise Eyes('INVALID_ARGS', 'a text cannot hold the sign 0')
    if user32.IsHungAppWindow(h): raise Eyes('APP_UNRESPONSIVE', SAYS['APP_UNRESPONSIVE'])
    def work(w): w.client(end - time.monotonic() - .05); what == 'show' and _made(e, gate); way(Hand(w, e, gate), value); return 'ok'
    waits = lambda: gate.sent and _answers(h)  # it took the press and has not come back from it, yet its window answers: it shows a dialog or a menu and waits for the person
    may_wait = what in ('press', 'expand', 'collapse') or what == 'select' and value is None
    if _ask(work, secs, enough=waits if may_wait else None) is not LEFT or may_wait and waits(): return 'ok'
    raise Eyes('TIMEOUT', f'the program did not finish within {secs:g} s', gate.close())

MUCH = 200000
def _text_of(ref_id, secs=2.0, most=0):
    """All the text in a control, 200000 signs at most, with \\n between lines. '' when it is empty, None when it has no text to give or is a password field."""
    if isinstance(ref_id, _Row): return ref_id.text
    e, h = _find(ref_id); end = time.monotonic() + secs
    if user32.IsHungAppWindow(h): raise Eyes('APP_UNRESPONSIVE', SAYS['APP_UNRESPONSIVE'])
    def work(w):
        w.client(end - time.monotonic() - .05); c = Hand(w, e, full=False)
        if c.secret: return None
        text = c.value if c.readonly is False else None  # what a field holds. The value of a page is only its address, so everything else is asked for its text first
        if not text and (p := c.pattern('Text')):
            whole = _get('IUIAutomationTextPattern.get_DocumentRange', p); s = c_void_p(); hr = _call('IUIAutomationTextRange.GetText', whole, most or MUCH, byref(s)) if whole else 0; _drop(whole, p); _check(hr, 'GetText'); text = _string(s.value) or text or ''
        if text is None and c.readonly is not None: text = c.value or ''
        if text and (c.cls or '')[:8].lower() == 'richedit': text = text.removesuffix('\r')  # rich text always ends with a paragraph mark that nobody typed
        return None if text is None else text[:MUCH].replace('\r\n', '\n').replace('\r', '\n')
    r = _ask(work, secs)
    if r is LEFT: raise Eyes('TIMEOUT', f'the program did not answer within {secs:g} s')
    return r


def mark_text(ref_id, first, last='', nth=1, secs=3.0):
    """Marks these words in a text, the NTH place where they stand, as with the mouse; with LAST everything from FIRST to there. The marked text. None: this control has no text that can be marked; a number: only so often do they stand there."""
    e, h = _find(ref_id)
    def work(w):
        w.client(secs); c = Hand(w, e, full=False); k = _window(e); kind = _class(k).lower() if k else ''
        if kind.startswith(('edit', 'richedit', 'tedit', 'tmemo', 'windowsforms10.edit', 'windowsforms10.richedit')):  # an ordinary field of Windows is told from where to where
            n = _send(k, 0x0E); b = create_unicode_buffer(min(n, 2_000_000) + 2); _send(k, 0x0D, len(b), ctypes.addressof(b), 3000); t = b.value.replace('\r\n', '\r') if 'rich' in kind else b.value; a = -1; import re
            look_for = lambda words, i: (m := re.compile(re.escape(words), re.I).search(t, i)) and m.span(); units = lambda i: len(t[:i].encode('utf-16-le', 'surrogatepass')) // 2  # for Windows an emoji is two signs. And lower() may make a word longer
            for i in range(nth):
                if not (at := look_for(first, a + 1)): return i
                a, z = at
            if last:
                if not (at := look_for(last, z)): return 0
                z = at[1]
            _send(k, 0xB1, units(a), units(z)); _send(k, 0xB7); return t[a:z]
        p = c.pattern('Text')
        if not p: return None
        whole = _get('IUIAutomationTextPattern.get_DocumentRange', p); held = [p, whole]; START, END = 0, 1
        def look(words, inside):
            b = _bstr(words)
            try: r = _get('IUIAutomationTextRange.FindText', inside, b, 0, 1); held.append(r); return r
            finally: _free(b)
        def after(r): x = _get('IUIAutomationTextRange.Clone', whole); held.append(x); _check(_call('IUIAutomationTextRange.MoveEndpointByRange', x, START, r, END), 'move'); return x
        try:
            r, rest = None, whole
            for i in range(nth):
                r = look(first, rest)
                if not r: return i
                rest = after(r) if i < nth - 1 or last else rest
            if last:
                z = look(last, rest)
                if not z: return 0
                _check(_call('IUIAutomationTextRange.MoveEndpointByRange', r, END, z, END), 'move')
            _call('IUIAutomationTextRange.ScrollIntoView', r, 1); _check(_call('IUIAutomationTextRange.Select', r), 'Select'); s = c_void_p(); _check(_call('IUIAutomationTextRange.GetText', r, 4000, byref(s)), 'GetText'); return _string(s.value) or ''
        finally: _drop(*[x for x in held if x])
    r = _ask(work, secs)
    if r is LEFT: raise Eyes('TIMEOUT', f'the program did not answer within {secs:g} s')
    return r


# ---- short ways for pc
def focused(secs=1.0):
    try: return _focused(secs)
    except Eyes: return None
def text_of(ref_id, secs=2.0):
    try: return _text_of(ref_id, secs)
    except Eyes: return None
def beginning(ref_id, most, secs=.4):  # the first signs of it: a long document is asked for no more than that, for all of it takes seconds
    t = _text_of(ref_id, secs, most); return t and t[:most]
def cell(ref_id, at=None, down=0, right=0, secs=1.0):
    """What one cell of a table holds: the one in row and column AT, or the one so many rows further down and columns further right of this one. With at='where' the (row, column) of this one.
    None when that cannot be told: only a table that knows its rows and columns can. Reading one cell takes milliseconds, looking for it by name in a big sheet a third of a second."""
    e, h = _find(ref_id)
    def work(w):
        w.client(secs); have = []
        def of(x, name): c = Hand(w, x, full=False); p = c.pattern(name); have.append(p); return p
        try:
            item = of(e, 'GridItem'); y, x = c_int(), c_int()
            if not item or _call('IUIAutomationGridItemPattern.get_CurrentRow', item, byref(y)) < 0 or _call('IUIAutomationGridItemPattern.get_CurrentColumn', item, byref(x)) < 0: return None
            if at == 'where': return y.value, x.value
            row, column = at or (y.value + down, x.value + right); grid = _get('IUIAutomationGridItemPattern.get_CurrentContainingGrid', item); have.append(grid); p = grid and of(grid, 'Grid')
            if not p: return None
            one = _get('IUIAutomationGridPattern.GetItem', p, row, column); have.append(one)
            return None if not one else Hand(w, one, full=False).value or ''
        finally: _drop(*have)
    try: r = _ask(work, secs)
    except Eyes: return None
    return None if r is LEFT else r
def _all(w, root, c, most):  # what lies in ROOT and fulfils the condition C
    a = _get('IUIAutomationElement.FindAllBuildCache', root, 4, c, w.question(ELEMENT, 'all')); n = c_int(); nodes, held = Nodes(), {}
    try:
        if a: _call('IUIAutomationElementArray.get_Length', a, byref(n))
        for i in range(min(n.value, most)):
            if not (e := _get('IUIAutomationElementArray.GetElement', a, i)): continue
            node = _reader(c_void_p.from_address(e).value)(e)[0]; node.update(depth=0, up=None)
            if node['ref_id'] is None: _drop(e)
            else: held[len(nodes)] = e
            nodes.append(node)
        return nodes, held
    except BaseException: _drop(*held.values()); raise
    finally: _drop(a)
def inside(ref_id, secs=1.0, most=80):
    """What lies in a control: the line to type into of a list, the entries of an open one."""
    if isinstance(ref_id, _Row): return Nodes()
    e, h = _find(ref_id)
    def work(w):
        w.client(secs); c = w.filter('all')
        try: return _all(w, e, c, most)
        finally: _drop(c)
    try: r = _ask(work, secs, undo=lambda r: r and _drop(*r[1].values()), about=h)
    except Eyes: return []
    return [] if r is LEFT else _remember(f'in {ref_id}', h, *r)
PARTED = {}  # kinds of windows that are searched part by part, because the whole takes long: the windows inside an Office window, first the one where most was found so far. {kind: {part: how often}}
def _parts(h):  # the windows that lie directly in this one
    out, k = [], user32.GetWindow(h, 5)
    while k and len(out) < 40:
        if user32.IsWindowVisible(k) and (r := _rect(k)).right > r.left and r.bottom > r.top: out.append(k)
        k = user32.GetWindow(k, 2)
    return out
def _whole(e, number):  # a whole number that came along with a control; 0 when there is none
    v = VARIANT(); return c_int(v.value & 0xffffffff).value if _call('IUIAutomationElement.GetCachedPropertyValue', e, number, byref(v)) >= 0 and v.kind == INT else 0
def _found_outside(w, h, held):  # is one of these in another window? Only asked where it could be: it is of another program, or this one has several windows. Not of an open menu: Office lets its entries stand in the window below it. None: one is of another program, and no window could be found around it. Then it is not taken either, but that proves nothing
    pid, outside = _pid(h), _border(h); more = None; walker = None; answer = False
    try:
        for e in held.values():
            if _whole(e, 30002) == pid:
                if more is None: more = user32.GetWindowLongW(h, -16) & 0xC00000 == 0xC00000 and sum(1 for k in _handles() if _pid(k) == pid and user32.GetWindowLongW(k, -16) & 0xC00000 == 0xC00000 and not user32.GetWindow(k, 4)) > 1
                if not more: continue
            x, mine = e, True
            for _ in range(60):  # a page of today lies deep: a dozen boxes and more
                if k := _whole(x, 30020): break
                walker = walker or _get('IUIAutomation.get_RawViewWalker', w.uia)
                try: up = _get('IUIAutomationTreeWalker.GetParentElementBuildCache', walker, x, w.question(ELEMENT, 'all'))
                finally: _drop(None if mine else x)
                x, mine = up, False
                if not x: break
            if not mine: _drop(x)
            if k and outside(k & 0xffffffff): return True
            if not k and _whole(e, 30002) != pid: answer = None
        return answer
    finally: _drop(walker)
def find(hwnd, name, secs=2.0, most=12, by='Name'):
    """The controls of a window with exactly this name, upper and lower case alike. The program looks itself, so this is quicker than reading everything."""
    h = _handle(hwnd); app = _program(_pid(h)).lower(); kind = app, _class(h)
    if by == 'Name' and not kind[1].startswith('Chrome_WidgetWin') and (r := _row(h, name)):
        try: return Nodes([{**r.node(), 'depth': 0, 'up': None}])
        except Eyes: pass
    if h in HUSHED and (hits := [x for k in _parts(h) for x in find(k, name, min(secs, .6), most, by)]): return Nodes(hits[:most])
    parts = _parts(h) if kind in PARTED else None; what = lambda k: (_class(k), _title(k)); parts and parts.sort(key=lambda k: -PARTED[kind].get(what(k), 0))
    if (cost := _pieced(h, app)) is not None:
        hits = Nodes()
        for k in sorted(_pieces(h), key=lambda k: cost.get(_bare_class(k), (.1, 0))[0]):
            if _too_slow(cost.get(_bare_class(k))) or hits and cost.get(_bare_class(k), (.1, 0))[0] > .15: continue  # the quick ones are all asked: the same name may stand in the tree and on a button
            if not _paid(h, k, min(secs, 2)): break
            try: hits.extend({**x, 'up': None} for x in find(k, name, min(secs, .6), most, by))
            except Eyes: OWES[h] = time.monotonic(); _again_slow(cost, k); continue
        return hits
    def work(w):
        w.client(secs)
        if _by_level(h) or _touchy(w, h, app) or _covered(h) or not kind[1].startswith('Chrome_WidgetWin') and _long(h, 1500): return None  # looked for by name, every one of the thousands in the list would be asked
        c = w.where(by, name, 1); nodes, held = Nodes(), {}; t = time.monotonic()
        try:
            for k in parts or [h]:
                root = _get('IUIAutomation.ElementFromHandle', w.uia, k)
                try: some, refs = _all(w, root, c, most) if root else ([], {})
                finally: _drop(root)
                held.update({i + len(nodes): e for i, e in refs.items()}); nodes.extend(some)
                if parts and some: PARTED[kind][what(k)] = PARTED[kind].get(what(k), 0) + 1; break
            if not parts and time.monotonic() - t > .09 and len(_parts(h)) > 2: PARTED[kind] = {}
            if held and (o := _found_outside(w, h, held)) is not False: _drop(*held.values()); held.clear(); o and _leaks(h, sure=True); return None
            return nodes, held
        except BaseException: _drop(*held.values()); raise
        finally: _drop(c)
    try: r = _ask(work, secs, undo=lambda r: r and _drop(*r[1].values()), about=h)
    except Eyes as e:
        if e.code not in ('ACTION_FAILED', 'TIMEOUT') or kind[1].startswith('Chrome_WidgetWin') or not _leads_out(h, secs): e.code == 'TIMEOUT' and _froze(h, app); raise
        r = None
    if r is LEFT:
        if kind[1].startswith('Chrome_WidgetWin') or not _leads_out(h, secs): _froze(h, app); raise Eyes('TIMEOUT', f'the program did not answer within {secs:g} s')
        _open.pop(h, None); r = None
    if r is None: q = name.lower(); return [{**n, 'up': None, 'depth': 0} for n in tree(h) if n['ref_id'] and (n['name' if by == 'Name' else 'aid'] or '').lower() == q][:most]  # taken out of the tree they stand alone
    if not r[0] and by == 'Name' and h not in HUSHED and _popup_on(h):  # perhaps it tells of nothing but its last popup: reading it all shows that, and from then on its parts are asked
        try: tree(h, secs=min(secs, 1))
        except Eyes: pass
        if h in HUSHED: return find(hwnd, name, secs, most, by)
    return _remember(f'find {h}', h, *r)
HOLDERS, DULL, HOLD = {}, set(), {'list', 'listbox', 'table', 'grid', 'outline', 'group'}  # {window: the lists in it, as it was read last, and where they lie}; the programs that take too long to look into theirs
def far(hwnd, secs=.6, want='', most=4000):
    """Entries of the long lists in a window that was just read, out of sight as well: [node], of which no more is known than the name. The File Explorer and most programs of today tell only of the entries that they show.
    The list itself knows them all, and finds one by its name in a thousandth of a second. act(ref, 'show') brings it into sight. WANT: only those of that name, three at most. 'of': where the list lies that it stands in"""
    h = _handle(hwnd); app = _program(_pid(h)).lower(); its = [r for k in dict.fromkeys((h, *_parts(h), *_pieces(h))) for r in HOLDERS.get(k, ())]
    if not its or app in DULL or app in CAREFUL or app in FREEZES or _by_level(h): return []
    def work(w):
        w.client(secs); nodes, held, end = Nodes(), {}, time.monotonic() + secs - .1
        try:
            for r, box in its:
                if not (p := _part(r.element, 'ItemContainer')): continue
                try:
                    last, before = None, len(nodes)
                    while len(nodes) < (3 if want else most) and time.monotonic() < end:
                        v = VARIANT(TEXT, value=_bstr(want)) if want else VARIANT(); e, name, k = c_void_p(), c_void_p(), c_int()
                        try: hr = _call('IUIAutomationItemContainerPattern.FindItemByProperty', p, last, NUMBER['Name'] if want else 0, v, byref(e))
                        finally: oleaut32.VariantClear(byref(v))
                        if hr < 0 or not e.value: break
                        last = held[len(nodes)] = e.value; _call('IUIAutomationElement.get_CurrentName', last, byref(name)); _call('IUIAutomationElement.get_CurrentControlType', last, byref(k))
                        nodes.append({'ref_id': None, 'role': 'option' if k.value in (0, CUSTOM) else ROLE.get(k.value, 'option'), 'name': _string(name.value)[:LONGEST], 'value': None, 'states': ['offscreen'], 'bounds': _box(RECT()), 'available_actions': ['ScrollTo'], 'aid': None, 'cls': '', 'depth': 0, 'up': None, 'of': box})
                    if want and len(nodes) > before: break
                finally: _drop(p)
            return nodes, held
        except BaseException: _drop(*held.values()); raise
    try: r = _ask(work, secs, undo=lambda r: _drop(*r[1].values()), about=h)
    except Eyes as e: e.code == 'TIMEOUT' and DULL.add(app); return []
    if r is LEFT: DULL.add(app); return []
    return _remember(f'far {h}', h, *r)
def kind(hwnd, number=50000, secs=1.0, most=80, whole=True):
    """The controls of one kind in a window, by the number that UI Automation has for it (50000: a button, 50030: a document), without reading the rest of the window. When that is not possible the whole of it is read, which may take seconds; WHOLE False: never."""
    h = _handle(hwnd); app = _program(_pid(h)).lower()
    def work(w):
        w.client(secs)
        if _by_level(h) or _touchy(w, h, app) or _covered(h): return None
        c = w.where('ControlType', number); root = _get('IUIAutomation.ElementFromHandle', w.uia, h)
        try: return _all(w, root, c, most) if root else (Nodes(), {})
        finally: _drop(root, c)
    try: r = None if _pieced(h, app) is not None else _ask(work, secs, undo=lambda r: r and _drop(*r[1].values()), about=h)
    except Eyes as e:
        if e.code not in ('ACTION_FAILED', 'TIMEOUT'): raise
        r = None
    if not whole and (r is None or r is LEFT): raise Eyes('TIMEOUT', 'it cannot be asked for its buttons alone')
    return [n for n in tree(h) if n['role'] == ('document' if number == 50030 else 'button')] if r is None or r is LEFT else _remember(f'kind {h}', h, *r)
def where(ref_id, secs=1.0):
    """Where a control is now."""
    if isinstance(ref_id, _Row): ref_id.check(); return ref_id.box()
    e, h = _find(ref_id); r = RECT(); _ask(lambda w: _check(_call('IUIAutomationElement.get_CurrentBoundingRectangle', e, byref(r)), 'where'), secs); return _box(r)
def at(x, y, aid=None, secs=1.0):
    """The control under a point of the screen, with a reference; None when there is none. With AID the first one from there outwards that is called this inside its program.
    It takes a few milliseconds, whatever the window holds: for whoever knows already where something comes up."""
    def work(w):
        w.client(secs); p = c_void_p(); walker = _get('IUIAutomation.get_RawViewWalker', w.uia)
        if _call('IUIAutomation.ElementFromPoint', w.uia, POINT(int(x), int(y)), byref(p)) < 0 or not p.value: _drop(walker); return None
        e = p.value
        try:
            for _ in range(5):
                now = _get('IUIAutomationElement.BuildUpdatedCache', e, w.question(ELEMENT, 'all')); node = _reader(c_void_p.from_address(now).value)(now)[0]; _drop(now)
                if aid is None or node['aid'] == aid: node.update(depth=0, up=None); r = e; e = None; return Nodes([node]), {0: r}
                up = _get('IUIAutomationTreeWalker.GetParentElement', walker, e); _drop(e); e = up
                if not e: return None
        finally: _drop(e, walker)
    try: r = _ask(work, secs, undo=lambda r: r and _drop(*r[1].values()))
    except Eyes: return None
    if r is None or r is LEFT: return None
    return _remember(f'at {x},{y}', user32.GetForegroundWindow(), *r)[0]
def now(ref_id, secs=1.0):  # how a control is at this moment, without looking for it again. None when it is gone
    if isinstance(ref_id, _Row):
        try: ref_id.check(); return ref_id.node()
        except Eyes: return None
    def work(w):
        w.client(secs); n = _get('IUIAutomationElement.BuildUpdatedCache', e, w.question(ELEMENT, 'all'))
        if not n: return None
        try: return {**_reader(c_void_p.from_address(n).value)(n)[0], 'ref_id': ref_id}
        finally: _drop(n)
    try: e, _ = _find(ref_id); r = _ask(work, secs)
    except Eyes: return None
    return None if r is LEFT else r
def same(a, b, secs=1.0):
    """Are these two one and the same control?"""
    if isinstance(a, _Row) or isinstance(b, _Row): return isinstance(a, _Row) and isinstance(b, _Row) and (a.window, a.i) == (b.window, b.i)
    try:
        (x, h), (y, _) = _find(a), _find(b)
        def work(w): w.client(secs); out = c_int(); return _call('IUIAutomation.CompareElements', w.uia, x, y, byref(out)) >= 0 and bool(out.value)
        return _ask(work, secs) is True
    except Eyes: return False
def hits(ref_id, x, y, secs=1.0):
    """Would a click at this point reach the control? Yes when it, something in it, or the box it lies in is there; no when something else lies over it. None when nobody can tell."""
    if isinstance(ref_id, _Row): b = ref_id.box(0); return user32.WindowFromPoint(POINT(int(x), int(y))) == ref_id.window and b['y'] <= y < b['y'] + b['height']
    e, h = _find(ref_id)
    def work(w):
        w.client(secs); p = c_void_p()
        if _call('IUIAutomation.ElementFromPoint', w.uia, POINT(int(x), int(y)), byref(p)) < 0 or not p.value: return None
        walker = _get('IUIAutomation.get_RawViewWalker', w.uia); same = c_int(); like = lambda a, b: _call('IUIAutomation.CompareElements', w.uia, a, b, byref(same)) >= 0 and bool(same.value)
        def climbs(a, b, levels):  # is B one of the boxes around A, or A itself?
            now, first = a, True
            for _ in range(levels):
                if like(now, b): first or _drop(now); return True
                up = _get('IUIAutomationTreeWalker.GetParentElement', walker, now); first or _drop(now); now, first = up, False
                if not now: return False
            _drop(now); return False
        def alike():  # two controls that lie on each other in the same place are one thing for whoever clicks there
            a, b = RECT(), RECT(); ok = _call('IUIAutomationElement.get_CurrentBoundingRectangle', p.value, byref(a)) >= 0 and _call('IUIAutomationElement.get_CurrentBoundingRectangle', e, byref(b)) >= 0; size = lambda r: max(r.right - r.left, 0) * max(r.bottom - r.top, 0)
            both = max(min(a.right, b.right) - max(a.left, b.left), 0) * max(min(a.bottom, b.bottom) - max(a.top, b.top), 0); return ok and size(b) > 0 and both > .6 * size(b) and size(a) < 2.5 * size(b)
        def owner(a):  # the window that A stands in
            now, first = a, True
            for _ in range(12):
                if h := _window(now): first or _drop(now); return h
                up = _get('IUIAutomationTreeWalker.GetParentElement', walker, now); first or _drop(now); now, first = up, False
                if not now: return 0
            _drop(now); return 0
        def ghost():  # the File Explorer of Windows 11 goes on saying that a menu lies there, long after it was closed. Which window the mouse would reach Windows itself knows
            u, over, own = user32.WindowFromPoint(POINT(int(x), int(y))), owner(p.value), owner(e); holds = lambda a: a == u or bool(user32.IsChild(a, u)); return bool(u and over and own) and holds(own) and not holds(over)
        try: return climbs(p.value, e, 9) or climbs(e, p.value, 5) or alike() or (None if ghost() else False)
        finally: _drop(p.value, walker)
    try: r = _ask(work, secs)
    except Eyes: return None
    return None if r is LEFT else r
