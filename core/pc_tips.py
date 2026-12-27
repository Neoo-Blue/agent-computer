"""What is worth knowing about a program before the first step, found out by agents at work and tried again before it was written down here. pc know APP shows it.
Only what cannot be seen in the program itself, or what cost somebody time. Nothing is taken from strangers: whoever wants to add something sends a change to this file."""
SAME = {  # programs that are the same on every system, by what their name begins with
 'libreoffice-writer': [
  'A new table has no lines that print unless its style is chosen in the same window: click "Default Table Style" before click "Insert". For one that is there already: the cursor in it, click "AutoFormat Styles...", wait "AutoFormat", click "Default Table Style", click "OK".'],
}
LINUX = {
 'audacity': [
  '''A sound with everything that happens to it, in one text instead of many steps: click "Tools > Nyquist Prompt...", key ctrl+a, type <<END with the lines  ;type generate  |  ;version 4  |  (mult (pwlv 0.8 2 0.8 3 0) (stretch-abs 3 (hzosc 440)))  and click "OK" (in Audacity 3 it is called "Apply"). That is 440 Hz for 3 seconds at 0.8 of full loudness, fading out from second 2 to 3: pwlv takes a loudness, then a time and a loudness, as often as needed. sim adds sounds, (at-abs 1.5 ..) lets one begin later, (noise) is noise. With ;type process in the first line it changes what is marked: that is called *track*, and a time of 1 is its whole length, (mult *track* (pwlv 1 1 0)) fades it out.''',
  'The times in its windows (Duration, and Start and End at the bottom) are drawn: click the first digit that is to change, and type the digits one after the other, without the letters between them.'],
 'gimp': [
  '''pc in gimp <<'E' .. E does Script-Fu in its open window, in a fraction of a second. Ready there, in GIMP 2 and 3 alike: (new 800 600 '(0 0 139)) makes a picture in that colour and shows it, (words "Hello" 200 '(255 255 255)) puts text into the middle, 200 pixels high (behind that X Y: with its upper left corner there), (export "/path.png") writes the whole picture as it is seen. img and layer are the picture that was opened last and its layer, names stay from piece to piece, and a mistake is told with its place. pc look gimp shows what came of it.'''],
}
TIPS = {
 'blender': [
  "Python in its open window: pc in blender <<'E' .. E. Names stay from piece to piece, and bpy, bmesh, np, math, Vector are there. show() draws the window in the middle of a piece; view(turn=20, up=15, far=8, at=(0, 0, 1), shading=\"MATERIAL\", bare=True) turns the 3D view, bare without grid, handles and panels; whole() lets it fill the window; empty() clears the scene.",
  "Send the pieces ahead, ten to thirty lines each: pc then in blender <<'E' .. E. The first shape stands there within seconds and grows while you write on. pc look blender in between waits for them and shows what has come of it.",
  "render(\"C:/work/x.png\", 1200, 1500, samples=64) renders so that it can be watched in this window, then pc wait file PATH 600; view(..) brings the 3D view back. Any other call of an operator that takes long holds the window until it is over. A long piece is better written into a file, to be changed and sent once more: pc then in blender < body.py",
  "It must have been opened with pc open blender [FILE]: one that the person has started takes nothing from outside."],
 'powerpnt': [
  'Whole presentations: pc py with app = Dispatch("PowerPoint.Application"); app.Visible = True; p = app.Presentations.Add(); s = p.Slides.Add(1, 12). 12 is an empty slide, a wide one has 960 x 540 points, a colour is 0xBBGGRR.',
  'A chart: c = s.Shapes.AddChart2(-1, 51, x, y, w, h, True).Chart; c.ChartData.Activate(); wb = c.ChartData.Workbook; ws = wb.Worksheets(1); ws.ListObjects(1).Resize(ws.Range("A1:B6")); fill the cells, set series, labels and axes, and only then wb.Close(). Whoever reads a series after that brings PowerPoint down.',
  'A link to another slide: shape.ActionSettings(1).Hyperlink.SubAddress = f"{t.SlideID},{t.SlideIndex},Slide {t.SlideIndex}".',
  'Paragraphs of a text: shape.TextFrame.TextRange.Paragraphs(1). TextFrame2.TextRange.Paragraphs(1) fails from Python.',
  'To see slides without turning pages: s.Export(file, "PNG", 1280, 720), then show(Image.open(file)), several at once on one sheet.',
  'To play it: st = p.SlideShowSettings; st.StartingSlide = 1; st.EndingSlide = p.Slides.Count; st.Run(). With only the start set it ends at once. In the show the slide fills the screen: x * width / 960, and the black bars above and below. p.SlideShowWindow.View.CurrentShowPosition is 0 while one slide turns into the next.',
  'When a program stopped in the middle of a chart, its table is still open and no other chart can begin: x = GetActiveObject("Excel.Application"), then x.Workbooks(1).Close(False). Numbers that break in a label: DataLabels().Format.TextFrame2.WordWrap = False.',
  'One slide turns into the next: t.SlideShowTransition.EntryEffect = 3954 (Morph). Shapes that are called the same, with !! in front, move over, and a picture cropped another way (PictureFormat.Crop) is a camera that goes closer.',
  'By hand: a picture from Paint (ctrl+a, ctrl+c) of 1280 x 720 fills a slide exactly after ctrl+v, ctrl+shift+[ puts it behind the text. A chart copied in Excel takes the colours of the slide.'],
 'web_photopea.com': [
  'It takes the scripts of Photoshop: js("window.postMessage(%s, \'*\'); 0" % json.dumps(SCRIPT)) in its page, a second after wait_for_load(). A text: t = d.artLayers.add(); t.kind = LayerKind.TEXT; t.textItem.contents = "LAMP". A new picture on white: app.documents.add(400, 160, 72, "name", NewDocumentMode.RGB, DocumentFill.WHITE).',
  'It answers a script only to a page that holds it in a frame (echoToOE, saveToOE), so do not wait for one. A file comes out with click("File"); click("Export as"); click("PNG"); click("Save"): a download, called like the document.'],
 'excel': [
  'Whole tables: pc py with x = GetActiveObject("Excel.Application") for the one that is open, or Dispatch("Excel.Application"); x.Visible = True; b = x.Workbooks.Add(); b.Worksheets(1).Range("A1:B3").Value = (("Month", "Sales"), ("May", 120), ("June", 90)).',
  'By hand: an empty first cell makes the first column the names below a chart: table excel "|Sold" "2024|9". alt+f1 makes the chart from where the cursor is.'],
 'winword': [
  'Long documents: pc py with w = GetActiveObject("Word.Application"), d = w.ActiveDocument, styles by number (-2 is Heading 1, -3 Heading 2, -1 Normal), so that they work in every language.',
  'By hand: ctrl+alt+1 to 3 are headings. A picture or chart comes in with ctrl+v; its size stands on the tab that appears then.'],
 'msaccess': [
  '''A whole database in one pc py, tried and right as it stands; put your own tables, rows and words in:
a = Dispatch("Access.Application"); a.NewCurrentDatabase(r"C:\\work\\club.accdb"); db = a.CurrentDb(); run = lambda s: db.Execute(s, 128)
run("CREATE TABLE People (PersonID COUNTER PRIMARY KEY, FullName TEXT(60) NOT NULL, Since DATETIME)")
run("CREATE TABLE Loans (LoanID COUNTER PRIMARY KEY, PersonID LONG NOT NULL CONSTRAINT PeopleLoans REFERENCES People (PersonID), LentOn DATETIME NOT NULL, BackOn DATETIME)")  # a link that is kept to
for r in ("'Ann', #2026-03-04#", "'Ben', #2026-05-01#"): run(f"INSERT INTO People (FullName, Since) VALUES ({r})")
db.CreateQueryDef("Out now", "SELECT FullName, LentOn, Date() - LentOn AS Days FROM People INNER JOIN Loans ON People.PersonID = Loans.PersonID WHERE BackOn Is Null")
f = a.CreateForm(); f.RecordSource = "Loans"; f.Caption = "Enter a loan"; n = f.Name
for i, (field, kind) in enumerate((("PersonID", acComboBox), ("LentOn", acTextBox), ("BackOn", acTextBox))):
    c = a.CreateControl(n, kind, acDetail, "", field, 2200, 300 + 450 * i, 4000, 320); a.CreateControl(n, acLabel, acDetail, c.Name, "", 300, 300 + 450 * i, 1700, 320).Caption = field
    if kind == acComboBox: c.RowSource = "SELECT PersonID, FullName FROM People"; c.ColumnCount = 2; c.ColumnWidths = "0;4000"
a.DoCmd.Close(acForm, n, acSaveYes); a.DoCmd.Rename("Enter a loan", acForm, n); a.DoCmd.OpenForm("Enter a loan"); a.DoCmd.OpenQuery("Out now"); print(a.DCount("*", "People"))  # RecordCount says 0 until all was read
The file is held by Access alone until it is opened again. Dispatch gives the Access whose window is to be seen.''',
  'By hand: click "New blank database", and a window for the file comes up, or a line "File Name" with a button Create: the whole path goes there. In the first cell of a new table: click "Click to Add", choose the kind, type the name of the column, return, and so on. Then table msaccess fills the rows.',
  'A query in SQL: Create, Query Design, close the list of tables, SQL View, then type the whole statement and press Run.'],
 'mspaint': [
  'pc draw paint size=1600x900 "save=..." <<SVG paints any SVG with the mouse, in as many colours as you like: a simple one in ten seconds, a scene with five hundred parts in a minute. Curves, thick lines and areas without outlines come out best. Meanwhile other parts of a pc do go on.'],
 'prusa-slicer': [
  'key ctrl+i brings a model in: wait "Choose one or more files", type the whole path, return. ctrl+r slices it, done when "Used Filament (g)" can be read (give that wait 60 seconds or more), ctrl+g saves the G-code. When it starts, a window "App Update available" may lie in front: ?click "App Update available" Cancel.'],
 'vlc': [
  'key ctrl+o opens files (type the whole path, return), ctrl+y saves the playlist. When it starts, a window about updates may lie in front.'],
 'chrome': [
  'To look something up: pc web with print(search("words")) and print(*read_all([address, address], about="cost|price"), sep="\\n\\n"). It is much faster than turning pages, and nobody has to see it.'],
}
