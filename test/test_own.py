"""The own words of a program, the job that is kept, and going on after a mistake: nothing is opened, nothing is pressed."""
import pathlib, shutil, sys, tempfile, time; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_own as O
bad = []
def check(what, ok, more=''): print('ok   ' if ok else 'WRONG', what, more); ok or bad.append(what)
O.KEPT = pathlib.Path(tempfile.mkdtemp()); import atexit, shutil; atexit.register(shutil.rmtree, O.KEPT, True); READ = O.READ
O.READ['shop-application'] = {'const': {'shRed': 3, 'shBlue': 5}, 'calls': [['Application', 'CreateForm', ['Name', 'Kind']], ['Form2', 'BeforeForm', []], ['Application', 'NewCurrentDatabase', ['Path']], ['Database', 'CreateRelation', ['Name', 'Table']], ['Form', 'Width', []], ['Invoice', 'Send', ['To']]]}
check('constants by their names, only those that are asked for', O.constants('Shop.Application', {'shRed', 'shGreen'}) == {'shRed': 3})
got = O.calls('Shop.Application', 'a database with relationships and a form'); check('the calls that fit, with what they take', got[0].startswith('Application.NewCurrentDatabase') and any(x.startswith('Database.CreateRelation(Name') for x in got) and any(x.startswith('Application.CreateForm(') for x in got) and not any('Invoice' in x for x in got), str(got))
check('constants.shBlue, whichever program it belongs to', O.Names(['Shop.Application']).shBlue == 5)
try: O.Names(['Shop.Application']).shPink; check('a name that there is not is said plainly', False)
except AttributeError as e: check('a name that there is not is said plainly', 'shPink' in str(e))
if sys.platform == 'win32':
    import pywintypes; tries_ = [0]
    def busy_():
        tries_[0] += 1
        if tries_[0] < 4: raise pywintypes.com_error(-2147417846, 'busy', None, None)
        return 'done'
    def refuses_(): tries_[0] += 1; raise pywintypes.com_error(-2147352567, 'no', None, None)
    check('a program that is busy is asked again', O.patient(busy_) == 'done' and tries_ == [4], str(tries_)); tries_[0] = 0
    try: O.patient(refuses_)
    except pywintypes.com_error: pass
    check('one that says no is not', tries_ == [1], str(tries_))
    t = time.time(); l = O.library('Shell.Application'); check('the library of a real program of Windows', any(n == 'MinimizeAll' for _, n, _ in l['calls']), f'{len(l["calls"])} calls in {(time.time() - t) * 1000:.0f} ms')
shutil.rmtree(O.KEPT, ignore_errors=True); print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
