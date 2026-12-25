"""A job that went well becomes a form that others fill in: nothing is opened, nothing is pressed."""
import ast, pathlib, sys; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_again as A
bad = []
def check(what, ok, more=''): print('ok   ' if ok else 'WRONG', what, more); ok or bad.append(what)
one = '''import datetime as dt
D = lambda s: dt.datetime.strptime(s, "%Y-%m-%d")
app = Dispatch("Access.Application")'''
look = 'print(app.Name, app.Version)'
two = '''db = app.NewCurrentDatabase(r"P:\\work\\library.accdb")
def fill(table, names, rows):
    for r in rows: db.Execute(f"INSERT INTO {table} ({names}) VALUES ({r})")
fill("Members", "FirstName LastName Since", [("Alma", "Brunn", D("2019-03-04")), ("Jonas", "Feld", D("2020-09-15"))])
frm = app.CreateForm(); frm.Caption = "Members"; frm.Width = 7000
db.Execute("SELECT * FROM Members")'''
parts = [['py', one], ['py', look], ['py', two]]; names, form = A.blanks(parts)
check('what only looks is left out, what later pieces build on stays', len(form) == 2 and 'Dispatch("Access.Application")' in form[0][1])
check('a whole table is one thing to fill in', any('Brunn' in v and 'Feld' in v for v in names.values()), str(names))
check('the same word in two places is one blank', sum('Members' == ast.literal_eval(v) for v in names.values() if v[0] in '"\'') == 1)
check('no blank is called like something in the program', not {'rows', 'table', 'names', 'db', 'app'} & set(names))
back = A.filled(names, form, ''); check('filled in with what was there it is the same program', ast.dump(ast.parse(back[1][1])) == ast.dump(ast.parse(two)))
path = next(n for n, v in names.items() if 'library.accdb' in v); rows = next(n for n, v in names.items() if 'Brunn' in v); new = A.filled(names, form, f'{path} = r"P:\\work\\tools.accdb"\n{rows} = [("Ida", "Moor", D("2024-01-02"))]')
check('and with other content only that is another', "tools.accdb" in new[1][1] and 'Ida' in new[1][1] and 'Alma' not in new[1][1] and 'fill(' in new[1][1])
for wrong, why in (('nothing = 1', 'no "nothing"'), ('print(1)', 'only lines like')):
    try: A.filled(names, form, wrong); check('what does not fit is refused: ' + wrong, False)
    except ValueError as e: check('what does not fit is refused: ' + wrong, why in str(e), str(e)[:70])
steps = 'open "PrusaSlicer 2.9.3"\nkey prusa ctrl+i\ntype "Choose one or more files" "C:\\my models\\cube.stl"\nkey "Choose one or more files" return\ntable excel "Month|Sales" "May|120"'
names, form = A.blanks([['do', steps]]); check('steps as well: what was typed and what stood in a table', len(names) == 3 and '"PrusaSlicer 2.9.3"' in form[0][1] and '"Choose one or more files" {' in form[0][1], form[0][1].replace('\n', ' / '))
check('and back again', A.filled(names, form, '')[0][1] == steps)
block = 'open "Git GUI"\n[git-gui]\nclick "Create New Repository"\ntype "P:/work/notes6" "Directory"\nclick Create\ntype "First notes" "Initial Commit Message"\nwait notes6\ntype blue-7 "Enter password"\ntype git-gui <<END\nline one\nline two\nEND\nlook git-gui'
names, form = A.blanks([['do', A.without_secrets('do', block)]]); check('below [program] what is typed comes first, and is called like its field', {'directory', 'initial_commit_message', 'enter_password'} <= set(names) and ast.literal_eval(names['directory']) == 'P:/work/notes6', str(names))
check('no password is kept', 'blue-7' not in str(names) + str(form))
try: A.filled(names, form, 'directory = "P:/work/shop"'); check('and it has to be given anew', False)
except ValueError as e: check('and it has to be given anew', 'enter_password' in str(e), str(e))
new = A.filled(names, form, 'directory = "P:/work/shop"\nenter_password = "red-8"\nchange = {"Create New Repository": "Open Existing Repository"}')[0][1]
check('where the name of a file or folder is waited for, the new one is', 'wait "shop"' in new or 'wait shop' in new, new.replace('\n', ' / '))
check('a word that is no blank can be changed as well', '"Open Existing Repository"' in new and 'Create New' not in new)
check('a text of several lines stays one', 'line one\nline two\nEND' in new)
# a file is called by what became of it, so that whoever reads the form knows which is which
names, form = A.blanks([['do', 'open photos "C:\\a\\lamp.png"\nwait photos still\nclick photos "Save as copy"\nwait photos "Save As"\ntype photos "C:\\a\\turned.png"\nkey photos return\nwait file "C:\\a\\turned.png" 20'], ['do', '[vlc]\nwait "Open Media"\nclick "Add..."\nwait "Select files"\ntype "C:\\a\\in.wav"\nopen "C:\\a\\out"\nclick OK\nwait "lamp.png"\ntype "D:\\b\\y.txt"\n[end]\ntype "Export As" "C:\\a\\x.csv"']])
check('what is opened, what is saved, and by which window', names == {'open_file': repr('C:\\a\\lamp.png'), 'save_as': repr('C:\\a\\turned.png'), 'select_files': repr('C:\\a\\in.wav'), 'open_folder': repr('C:\\a\\out'), 'file': repr('D:\\b\\y.txt'), 'export_as': repr('C:\\a\\x.csv')} and list(names)[0] == 'open_file', str(names))
check('and the name of a file that is waited for goes along', 'wait file {save_as} 20' in form[0][1], form[0][1])
# a place on the disk may be written as everybody writes it, without a thought for what Python makes of it
names, form = A.blanks([['do', 'open photos "C:\\a\\lamp.png"\nclick photos Turn\ntype photos "C:\\a\\b.png" "Save as"\ntype photos "one" "Rows"']]); put = lambda new: [ast.literal_eval(x) for x in (A.filled(names, form, new)[0][1].split('"')[1::2])]
for how in ("open_file = 'C:\\Users\\new\\t.png'\nsave_as = \"D:\\x\\\"", "open_file = r'C:\\Users\\new\\t.png'\nsave_as = 'D:\\\\x\\\\'", "open_file = 'C:/Users/new/t.png'"):
    t = A.filled(names, form, how)[0][1]; check('as it is written it is meant: ' + how[:44].replace('\n', ' '), '"C:\\Users\\new\\t.png"' in t and '"D:\\x\\"' in t or '"C:/Users/new/t.png"' in t, t)
check('also in the rows of a table', A.as_written("rows = [('C:\\new', 1), ('a\\tb', 2)]") == "rows = [('C:\\\\new', 1), ('a\\tb', 2)]", A.as_written("rows = [('C:\\new', 1), ('a\\tb', 2)]"))
# text without quotes is text all the same
t = A.filled(names, form, 'open_file = C:\\in\\new lamp.png\nsave_as = D:\\x\\y.png')[0][1]; check('a place without quotes', '"C:\\in\\new lamp.png"' in t and '"D:\\x\\y.png"' in t, t)
names, form = A.blanks([['web', 'new_tab("https://a.b"); size = 3\nshape("o", 480, "sun")\nshape("r", 760, "roof")\nfill("Title", "first plan")']]); t = A.filled(names, form, '\n'.join(f'{n} = {v}' for n, v in zip([n for n, v in names.items() if v in ("'sun'", "'roof'", "'first plan'")], ('roof', 'two rooms', 'size'))))[0][1]
check('a word, two words, and a name that the job knows', "shape('o', 480, 'roof')".replace("'", '"') in t.replace("'", '"') and '"two rooms"' in t.replace("'", '"') and 'fill("Title", size)' in t.replace("'", '"'), t)
# a job that nobody has named is told by what is pressed in it
check('by what is pressed', A.deeds([['do', 'open photos "C:\\a\\lamp.png"\nclick "lamp.png" "Edit"\nclick photos "Rotate clockwise"\n# entry\nclick photos "Ann Field"\nclick photos "Save as copy..."\n[vlc]\nclick "Add"\nclick 12,40'], ['web', 'click("Export as"); click(\'PNG\')\nfill("Phone:", "1")\nclick(4)']]) == 'Edit > Rotate clockwise > Save as copy > Add > Export as > PNG', A.deeds([['do', 'open photos "C:\\a\\lamp.png"\nclick "lamp.png" "Edit"\nclick photos "Rotate clockwise"']]))
check('one press alone says nothing', A.deeds([['do', 'click word OK']]) == '')
# waiting: what was waited for in vain is not waited for again, and a pause ends when the page is quiet
vain = 'import time\nfor i in range(40):\n    time.sleep(.5)\n    if js("window.done"): break\nfor i in range(9):\n    time.sleep(.5)\n    if there("Ready"): break\ntime.sleep(3); click("Go")\nfor x in rows: time.sleep(.2); click(x)'
got = A.not_in_vain(vain, {3: 40, 6: 2}); check('a loop that has waited to its end asks once, the others as before', 'range(1)' in got and 'range(9)' in got and 'range(40)' not in got, got)
got = A.brisk(vain); check('a pause outside a loop ends when the page is quiet', 'quiet(3); click("Go")' in got and got.count('time.sleep') == 3, got)
# ---- found by reviewers
def form_of(*parts): return A.blanks([[k, A.without_secrets(k, t)] for k, t in parts])
names, form = form_of(['do', '[gimp]\nsave "/home/me/plan.png"\n[end]\nsave inkscape "/home/me/x.svg" over\nwait file /home/me/plan.png']); check('the step that saves is asked for its place', form[0][1] == '[gimp]\nsave {save_as}\n[end]\nsave inkscape {save_as2} over\nwait file {save_as}', form[0][1])
def refused(names, form, new, why):
    try: A.filled(names, form, new); return False
    except ValueError as e: return why in str(e)
names, form = form_of(['py', 'def fill(t, rows):\n    for r in rows: db.Execute(str(r))'], ['py', 'sel.TypeText("Dear Ms Novak,")'], ['py', 'fill("Loans", [("Emma", "Dune"), ("Ida", "Moor")])'], ['do', 'see excel Format\ntext excel "a long name of something"'], ['py', 'print(len(rows_of()))'])
check('a call whose answer nobody takes is work, a piece that only looked is none', len(form) == 3 and 'TypeText' in form[1][1], str(form))
names, form = form_of(['py', 'ws.Range("A1:B2").Value = [["Month", "Sales"], ["May", "120"]]\nd = [("Ann", D("2019-03-04")), ("Ben", D("2020-01-01"))]\nws.Range("C1").Value = d'], ['do', 'click excel "Insert"\nwait excel "Chart Title"\nlook excel']); check('rows in a program and steps after it', len(form) == 2 and any('Sales' in v for v in names.values()))
names, form = form_of(['py', 'text = open("in.txt").read()\ndoc.Content.Text = text'], ['do', 'type word "Best regards"\ntype word "Ann" "Name"']); back = A.filled(names, form, ''); check('no blank takes the name of a variable', 'text = open(' in back[0][1] and '"Best regards"' in back[1][1], str(names))
names, form = form_of(['py', '\u6807\u9898 = "\u4e94\u6708 \u62a5\u544a May"\n\u00fcberschrift = "Rechnung Mai"\napp.Run("Import")\nshow(\u6807\u9898)']); back = A.filled(names, form, ''); check('also not in other alphabets, and none is a word of Python', ast.dump(ast.parse(back[0][1])) == ast.dump(ast.parse(form_of(['py', '1'])[1][0][1] if 0 else '\u6807\u9898 = "\u4e94\u6708 \u62a5\u544a May"\n\u00fcberschrift = "Rechnung Mai"\napp.Run("Import")\nshow(\u6807\u9898)')) and 'import' not in names, str(names))
for field in ('Password', 'Senha', 'Wachtwoord', '\u041f\u0430\u0440\u043e\u043b\u044c', '\u30d1\u30b9\u30ef\u30fc\u30c9', '\ube44\ubc00\ubc88\ud638', 'L\u00f6senord', 'Has\u0142o', '\u5bc6\u78bc', 'Pwd', 'API key', 'PIN'): check(f'nothing is kept of what went into {field}', 'hunter2' not in A.without_secrets('do', f'type app hunter2 "{field}"\n? type app hunter2 "{field}"\n[app]\n?type hunter2 "{field}"'))
for code in ('type("app", "hunter2", "Password")', 'pw = "hunter2"', 'login = {"password": "hunter2", "user": "ann"}', 'user, password = "ann", "hunter2"', 'c.Open("DSN=x;UID=ann;PWD=hunter2;")', 'doc.SaveAs2(path, 16, Password="hunter2", WritePassword="hunter2")', 'api_key = "hunter2"', 'os.environ["DB_PASSWORD"] = "hunter2"', 'fill("Password", "hunter2")'): check(f'nor of this: {code[:44]}', 'hunter2' not in A.without_secrets('py', code), A.without_secrets('py', code))
same = 'passenger = "Ann Field"\npassage = "Genesis 1"\ntokens = "red green"\ncompass = "north"'; check('what only sounds like it stays', A.without_secrets('py', same) == same)
names, form = form_of(['py', 'doc.SaveAs2(r"C:\\x\\a.docx", 16, Password="open-1", WritePassword="write-2")']); check('each of two passwords is asked for', len([v for v in names.values() if '***' in v]) == 2 and refused(names, form, '', 'never kept'), str(names))
names, form = form_of(['do', 'type word on "Bold"\ntype word on "Italic"\ntype word 10 "Width"\ntype word 10 "Height"']); check('another field is another blank, though the same stood in it', {'bold', 'italic', 'width', 'height'} <= set(names) and 'on "Italic"' in A.filled(names, form, 'bold = "off"')[0][1].replace('"on"', 'on'), str(names))
names, form = form_of(['do', 'type notepad "Hello there"\nkey notepad ctrl+s']); new = A.filled(names, form, 'text = "one\\ntwo\\nEND"')[0][1]; check('a text of two lines, with the word END in it', 'type notepad <<ENDX\none\ntwo\nEND\nENDX\nkey notepad ctrl+s' == new, repr(new))
names, form = form_of(['do', 'type app "x" "Name"']); check('a field in a form takes one line', refused(names, form, 'name = "a\\nb"', 'one line'))
names, form = form_of(['do', 'type app <<END\nold\nEND\nclick app Send']); new = A.filled(names, form, 'text = "a\\nEND\\nclose app discard"')[0][1]; check('no line of a text becomes a step', new == 'type app <<ENDX\na\nEND\nclose app discard\nENDX\nclick app Send', repr(new))
names, form = form_of(['do', 'click word \u65b0\u5efa\u62a5\u544a\nclick excel Insert\ntype app "C:\\a\\file.txt"']); check('a word is changed in Chinese as well, and one with a gap stays one word', '\u65b0\u5efa\u603b\u7ed3' in A.filled(names, form, 'change = {"\u62a5\u544a": "\u603b\u7ed3"}')[0][1] and 'click excel "Page Layout"' in A.filled(names, form, 'change = {"Insert": "Page Layout"}')[0][1])
check('a word is changed wherever it stands, also in a blank', any('folder.txt' in p[1] for p in A.filled(names, form, 'change = {"file": "folder"}')))
names, form = form_of(['do', 'double msinfo32 "Software Environment"\nclick msinfo32 "Environment Variables"\ntype msinfo32 12 Width\ntype "Export As" "C:\\a\\env.txt"']); new = A.filled(names, form, 'change = {"Environment Variables": "Program Groups", "12": "15", "export_as": "C:/b/groups.txt"}')[0][1]; check('one of the blanks is meant, by what stands in it or by its name', all(x in new for x in ('click msinfo32 "Program Groups"', 'type msinfo32 "15" Width', 'C:/b/groups.txt', '"Software Environment"')), repr(new))
names, form = form_of(['do', 'click excel Insert\ntype app "C:\\a\\file.txt"']); check('and what does not stand there is refused', refused(names, form, 'change = {"filing": "folder"}', 'does not stand') and refused(*form_of(['do', 'click app "Members list"\nclick app Members2']), 'change = {"Member": "Client"}', 'does not stand'))
names, form = form_of(['do', 'type "Save As" "C:\\work\\job.py"\nkey "Save As" return\nwait idle job.py\nkey job.py f5']); new = A.filled(names, form, 'save_as = r"C:\\work\\other.py"')[0][1]; check('the window that is called like the file', 'wait idle "other.py"' in new and 'key "other.py" f5' in new, repr(new))
names, form = form_of(['web', 'import json\nS="var d = 1; the picture that is made"\njs("window.postMessage(%s, \'*\'); 0" % json.dumps(S))\nout=r"C:\\a\\bell.png"']); new = A.filled(names, form, 's = \'say "%s" to s\'' if 's' in names else '')[0][1]
check('a blank called s is not the s of "%s"', 's' in names and 'S=\'say "%s" to s\'' in new and 'postMessage(%s,' in new, str(names) + ' ' + new)
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
