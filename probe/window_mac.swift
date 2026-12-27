// The window of test/basics.py on a Mac: swiftc window_mac.swift -o window && ./window STATE.json. It writes down how it stands whenever something has changed.
import AppKit
let out = CommandLine.arguments[1]; var log: [String] = [], pts = 0, box = "", way = "", came = ""  // came: the way of the pointer from the end of one line to the beginning of the next
func words(_ e: NSEvent) -> String {  // cmd stands for what ctrl is elsewhere: pc presses the one when it is asked for the other
    let f = e.modifierFlags; var n = (e.charactersIgnoringModifiers ?? "").uppercased(); if let k = [96: "F5", 97: "F6", 36: "Return", 53: "Escape"][Int(e.keyCode)] { n = k }
    return (["key " + n] + (f.contains(.shift) ? ["Shift"] : []) + (f.contains(.command) ? ["Control"] : [])).joined(separator: ", ")
}
class Flipped: NSView { override var isFlipped: Bool { true } }
class Press: NSButton {
    override func mouseDown(with e: NSEvent) { log.append("Left\(e.clickCount)") }
    override func rightMouseDown(with e: NSEvent) { log.append("Right\(e.clickCount)") }
    override func otherMouseDown(with e: NSEvent) { log.append("Middle\(e.clickCount)") }
}
class Canvas: NSView {
    override var isFlipped: Bool { true }
    override func draw(_ r: NSRect) { NSColor.white.setFill(); bounds.fill() }  // not r: it may be larger than the view, and then all the others lie under the paint
    func at(_ e: NSEvent) -> String { let p = convert(e.locationInWindow, from: nil); return "\(Int(p.x)),\(Int(p.y))" }
    override func updateTrackingAreas() { super.updateTrackingAreas(); trackingAreas.forEach(removeTrackingArea); addTrackingArea(NSTrackingArea(rect: bounds, options: [.mouseMoved, .activeAlways], owner: self)) }
    override func mouseMoved(with e: NSEvent) { way += at(e) + " " }
    override func mouseDown(with e: NSEvent) { pts = 0; box = at(e); came = way; way = "" }
    override func mouseDragged(with e: NSEvent) { pts += 1 }
    override func mouseUp(with e: NSEvent) { box += " " + at(e); way = at(e) + " "; log.append("line \(pts)") }
    override func scrollWheel(with e: NSEvent) { if e.scrollingDeltaY != 0 { log.append("wheel \(e.scrollingDeltaY > 0 ? 120 : -120)") } }
}
class Card: NSTextField, NSDraggingSource {
    func draggingSession(_ s: NSDraggingSession, sourceOperationMaskFor c: NSDraggingContext) -> NSDragOperation { [.copy, .move, .generic] }
    override func mouseDown(with e: NSEvent) {}
    override func mouseDragged(with e: NSEvent) { let i = NSDraggingItem(pasteboardWriter: "the blue card" as NSString); i.setDraggingFrame(bounds, contents: nil); beginDraggingSession(with: [i], event: e, source: self) }
}
class Place: NSTextField {
    func op(_ s: NSDraggingInfo) -> NSDragOperation { let m = s.draggingSourceOperationMask; return m == .copy ? .copy : m.contains(.generic) || m.contains(.move) ? .move : .copy }
    override func draggingEntered(_ s: NSDraggingInfo) -> NSDragOperation { op(s) }
    override func draggingUpdated(_ s: NSDraggingInfo) -> NSDragOperation { op(s) }
    override func performDragOperation(_ s: NSDraggingInfo) -> Bool {
        let p = s.draggingPasteboard, u = p.readObjects(forClasses: [NSURL.self], options: [.urlReadingFileURLsOnly: true]) as? [URL] ?? []
        log.append("drop " + (op(s) == .copy ? "Copy " : "Move ") + (u.isEmpty ? p.string(forType: .string) ?? "" : u.map { $0.lastPathComponent }.joined(separator: ","))); return true
    }
}
class Node { let name: String, kids: [Node]; init(_ n: String, _ k: [Node] = []) { name = n; kids = k } }
class Boss: NSObject, NSApplicationDelegate, NSTableViewDataSource, NSTableViewDelegate, NSOutlineViewDataSource, NSOutlineViewDelegate {
    let colours = ["red", "green", "blue", "yellow", "black"], rome = Node("Rome"); lazy var italy = Node("Italy", [rome]); lazy var places = [Node("Europe", [italy]), Node("Asia")]
    @objc func new(_: Any?) { log.append("new") }
    @objc func picture(_: Any?) { log.append("picture") }
    @objc func second(_: Any?) { log.append("second") }
    @objc func farAway(_: Any?) { log.append("far") }
    @objc func nothing(_: Any?) {}
    @objc func unfold(_ o: NSOutlineView) { let i = o.item(atRow: o.clickedRow); o.isItemExpanded(i) ? o.collapseItem(i) : o.expandItem(i) }
    func numberOfRows(in t: NSTableView) -> Int { colours.count }
    func cell(_ s: String) -> NSView { let c = NSTableCellView(), l = NSTextField(labelWithString: s); l.frame = NSRect(x: 2, y: 1, width: 110, height: 17); c.addSubview(l); c.textField = l; return c }
    func tableView(_ t: NSTableView, viewFor c: NSTableColumn?, row: Int) -> NSView? { cell(colours[row]) }
    func outlineView(_ o: NSOutlineView, numberOfChildrenOfItem i: Any?) -> Int { (i as? Node)?.kids.count ?? places.count }
    func outlineView(_ o: NSOutlineView, child n: Int, ofItem i: Any?) -> Any { (i as? Node)?.kids[n] ?? places[n] }
    func outlineView(_ o: NSOutlineView, isItemExpandable i: Any) -> Bool { !(i as! Node).kids.isEmpty }
    func outlineView(_ o: NSOutlineView, viewFor c: NSTableColumn?, item i: Any) -> NSView? { cell((i as! Node).name) }
    func applicationShouldTerminateAfterLastWindowClosed(_: NSApplication) -> Bool { true }
}
let app = NSApplication.shared, boss = Boss(); app.setActivationPolicy(.regular); app.delegate = boss
let bar = NSMenu(), first = NSMenuItem(), one = NSMenu(); bar.addItem(first); first.submenu = one; one.addItem(withTitle: "Quit", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
let fileItem = NSMenuItem(), file = NSMenu(title: "File"); bar.addItem(fileItem); fileItem.submenu = file; file.addItem(withTitle: "New sheet", action: #selector(Boss.new(_:)), keyEquivalent: "n").target = boss
let export = NSMenuItem(title: "Export", action: nil, keyEquivalent: ""), sub = NSMenu(title: "Export"); file.addItem(export); export.submenu = sub; sub.addItem(withTitle: "As picture", action: #selector(Boss.picture(_:)), keyEquivalent: "").target = boss
let editItem = NSMenuItem(), edit = NSMenu(title: "Edit"); bar.addItem(editItem); editItem.submenu = edit
for (t, a, k) in [("Undo", "undo:", "z"), ("Cut", "cut:", "x"), ("Copy", "copy:", "c"), ("Paste", "paste:", "v"), ("Select All", "selectAll:", "a")] { edit.addItem(withTitle: t, action: Selector((a)), keyEquivalent: k) }
app.mainMenu = bar
let top = NSScreen.main!.frame.height, w = NSWindow(contentRect: NSRect(x: 60, y: top - 40 - 640, width: 900, height: 600), styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false); w.title = "Basics Exam"; w.isReleasedWhenClosed = false
let all = Flipped(); w.contentView = all
@discardableResult func add<T: NSView>(_ v: T, _ name: String, _ x: CGFloat, _ y: CGFloat, _ b: CGFloat, _ h: CGFloat, _ on: NSView = all) -> T { v.frame = NSRect(x: x, y: y, width: b, height: h); v.setAccessibilityLabel(name); on.addSubview(v); return v }
let check = add(NSButton(checkboxWithTitle: "Remember me", target: nil, action: nil), "Remember me", 20, 10, 160, 24)
let small = add(NSButton(radioButtonWithTitle: "Small", target: boss, action: #selector(Boss.nothing(_:))), "Small", 20, 40, 80, 24), large = add(NSButton(radioButtonWithTitle: "Large", target: boss, action: #selector(Boss.nothing(_:))), "Large", 110, 40, 80, 24)
let combo = add(NSPopUpButton(), "Country", 20, 70, 160, 24); combo.addItems(withTitles: ["Austria", "Brazil", "Chile", "Denmark"]); combo.select(nil)
let num = add(NSTextField(string: "0"), "Count", 20, 104, 60, 22), whole = NumberFormatter(); num.formatter = whole; let step = add(NSStepper(), "Count steps", 84, 102, 20, 26); step.maxValue = 100; num.bind(.value, to: step, withKeyPath: "cell.doubleValue")
let track = add(NSSlider(value: 0, minValue: 0, maxValue: 100, target: nil, action: nil), "Loudness", 20, 138, 200, 30)
let day = add(NSDatePicker(), "Day", 20, 180, 200, 26); day.datePickerElements = .yearMonthDay; day.datePickerStyle = .textFieldAndStepper; let iso = DateFormatter(); iso.dateFormat = "yyyy-MM-dd"; day.dateValue = iso.date(from: "2026-01-01")!
let name = add(NSTextField(), "Name", 20, 216, 200, 24), longBox = add(NSScrollView(), "Remarks box", 20, 250, 200, 80), long = NSTextView(frame: NSRect(x: 0, y: 0, width: 200, height: 80)); long.setAccessibilityLabel("Remarks"); long.isAutomaticQuoteSubstitutionEnabled = false; longBox.documentView = long; longBox.borderType = .bezelBorder
let list = NSTableView(), listBox = add(NSScrollView(), "Colours box", 240, 10, 120, 130); list.addTableColumn(NSTableColumn(identifier: .init("c"))); list.headerView = nil; list.allowsMultipleSelection = true; list.rowHeight = 20; list.dataSource = boss; list.delegate = boss; list.setAccessibilityLabel("Colours"); listBox.documentView = list
let tree = NSOutlineView(), treeBox = add(NSScrollView(), "Places box", 240, 150, 160, 170), column = NSTableColumn(identifier: .init("p")); tree.addTableColumn(column); tree.outlineTableColumn = column; tree.headerView = nil; tree.rowHeight = 20; tree.dataSource = boss; tree.delegate = boss; tree.setAccessibilityLabel("Places"); tree.target = boss; tree.doubleAction = #selector(Boss.unfold(_:)); treeBox.documentView = tree
let tabs = add(NSTabView(), "Pages", 420, 10, 260, 116), p1 = NSTabViewItem(identifier: 1), p2 = NSTabViewItem(identifier: 2); p1.label = "First page"; p2.label = "Second page"; tabs.addTabViewItem(p1); tabs.addTabViewItem(p2)
let b2 = NSButton(title: "On the second page", target: boss, action: #selector(Boss.second(_:))); b2.frame = NSRect(x: 10, y: 20, width: 180, height: 30); p2.view!.addSubview(b2)
let press = add(Press(title: "Press me", target: nil, action: nil), "Press me", 420, 140, 120, 34); press.toolTip = "This button counts how often it is pressed (Ctrl+Shift+P)"
let drag = add(Card(labelWithString: "Drag me"), "Drag me", 420, 190, 100, 30), drop = add(Place(labelWithString: "Drop here"), "Drop here", 560, 190, 120, 60)
drag.drawsBackground = true; drag.backgroundColor = .systemBlue; drop.drawsBackground = true; drop.backgroundColor = .systemYellow; drop.registerForDraggedTypes([.string, .fileURL])
let field = add(NSScrollView(), "Far field", 420, 270, 260, 160), wide = Flipped(frame: NSRect(x: 0, y: 0, width: 1100, height: 900)); field.hasVerticalScroller = true; field.hasHorizontalScroller = true; field.scrollerStyle = .legacy; field.borderType = .lineBorder; field.documentView = wide; add(NSButton(title: "Far away", target: boss, action: #selector(Boss.farAway(_:))), "Far away", 900, 800, 120, 30, wide)
let canvas = add(Canvas(), "Canvas", 20, 345, 380, 200); canvas.setAccessibilityElement(true); canvas.setAccessibilityRole(.group)
NSEvent.addLocalMonitorForEvents(matching: .keyDown) { e in log.append(words(e)); return e }
var was = Data()
Timer.scheduledTimer(withTimeInterval: 0.06, repeats: true) { _ in
    let f = w.frame, o = field.contentView.bounds.origin, m = long.selectedRange(), n = tree.selectedRow >= 0 ? (tree.item(atRow: tree.selectedRow) as? Node)?.name ?? "" : ""
    let now: [String: Any] = ["check": check.state == .on, "small": small.state == .on, "large": large.state == .on, "combo": combo.titleOfSelectedItem ?? "", "num": Int(num.stringValue) ?? -1, "track": Int(track.doubleValue.rounded()), "date": iso.string(from: day.dateValue), "name": name.currentEditor()?.string ?? name.stringValue, "long": long.string, "list": list.selectedRowIndexes.map { boss.colours[$0] }, "node": n, "rome": tree.isItemExpanded(boss.italy),
        "tab": tabs.indexOfTabViewItem(tabs.selectedTabViewItem!), "log": Array(log.suffix(200)), "box": box, "came": came, "sx": Int(o.x), "sy": Int(o.y), "state": w.isMiniaturized ? "Minimized" : w.isZoomed ? "Maximized" : "Normal", "at": [Int(f.minX), Int(top - f.maxY), Int(f.width), Int(f.height)], "mark": (long.string as NSString).substring(with: m)]
    if let d = try? JSONSerialization.data(withJSONObject: now, options: .sortedKeys), d != was { was = d; try? d.write(to: URL(fileURLWithPath: out), options: .atomic) }
}
NSEvent.addLocalMonitorForEvents(matching: [.leftMouseDown, .leftMouseUp]) { e in let p = e.locationInWindow, v = w.contentView!.superview!.hitTest(p); log.append("\(e.type == .leftMouseDown ? "down" : "up") \(Int(p.x)),\(Int(w.frame.height - p.y)) \(v.map { String(describing: type(of: $0)) } ?? "nothing") n\(e.clickCount) t\(Int(e.timestamp * 1000) % 100000) \(app.isActive ? "" : "NOT ACTIVE") \(w.isKeyWindow ? "" : "NOT KEY")"); return e }
w.makeKeyAndOrderFront(nil); app.activate(ignoringOtherApps: true); app.run()
