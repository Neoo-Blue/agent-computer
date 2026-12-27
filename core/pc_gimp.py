"""pc in gimp: Script-Fu that is done by the GIMP that is open, in its own window, before the eyes of the person. On Linux it takes code over the session bus.
Each piece runs in a process of its own there, so what a piece defines is noted and handed on to the next one."""
import os, re, time

FIRST = r'''(define img #f) (define layer #f) (define pc-two (char=? (string-ref (car (gimp-version)) 0) #\2))
(if pc-two (begin (set! img (catch #f (vector-ref (cadr (gimp-image-list)) 0))) (set! layer (catch #f (car (gimp-image-get-active-layer img)))))
  (begin (set! img (catch #f (vector-ref (car (gimp-get-images)) 0))) (set! layer (catch #f (vector-ref (car (gimp-image-get-selected-layers img)) 0)))))
(define (new w h color)
  (set! img (car (gimp-image-new w h RGB)))
  (set! layer (car (if pc-two (gimp-layer-new img w h RGB-IMAGE "Background" 100 LAYER-MODE-NORMAL) (gimp-layer-new img "Background" w h RGB-IMAGE 100 LAYER-MODE-NORMAL))))
  (gimp-image-insert-layer img layer 0 0) (gimp-context-set-background color) (gimp-drawable-fill layer FILL-BACKGROUND) (gimp-display-new img) img)
(define (words text size color . at)
  (gimp-context-set-foreground color) (gimp-selection-none img)
  (let* ((t (car (if pc-two (gimp-text-fontname img -1 0 0 text 0 TRUE size PIXELS "Sans Bold") (gimp-text-font img -1 0 0 text 0 TRUE size (car (gimp-font-get-by-name "Sans-serif Bold"))))))
         (b (begin (gimp-image-select-item img CHANNEL-OP-REPLACE t) (cdr (gimp-selection-bounds img))))
         (mid (lambda (whole i) (- (quotient whole 2) (quotient (+ (list-ref b i) (list-ref b (+ i 2))) 2)))))
    (gimp-selection-none img)
    (if (pair? at) (gimp-layer-set-offsets t (- (car at) (car b)) (- (cadr at) (cadr b)))
      (gimp-layer-set-offsets t (mid (if pc-two (car (gimp-image-width img)) (car (gimp-image-get-width img))) 0) (mid (if pc-two (car (gimp-image-height img)) (car (gimp-image-get-height img))) 1)))
    t))
(define (export path)
  (let* ((d (car (gimp-image-duplicate img))) (n (string-length path)) (kind (substring path (max 0 (- n 4)) n))
         (l (if (member kind '(".jpg" "jpeg" ".bmp" ".JPG")) (car (gimp-image-flatten d)) (car (gimp-image-merge-visible-layers d CLIP-TO-IMAGE)))))
    (if pc-two (gimp-file-save RUN-NONINTERACTIVE d l path path) (gimp-file-save RUN-NONINTERACTIVE d path -1))
    (gimp-image-delete d) path))
'''  # the image that was opened last and its layer, and three words that mean the same in GIMP 2 and 3
ROUND = r'''(let* ((pc-in (open-input-file "@.scm")) (pc-out (open-output-file "@.said")) (pc-was (current-output-port)) (pc-hook *error-hook*) (pc-n 0) (pc-names '()) (pc-here (interaction-environment)) (pc-r #f))
(set! pc-r (call/cc (lambda (pc-exit) (set! *error-hook* (lambda x (if (more-handlers?) (apply throw x) (pc-exit (cons "pc-no" (cons pc-n x)))))) (set-output-port pc-out)
 (let pc-next ((x (read pc-in)) (r "")) (if (eof-object? x) r (let ((v (begin (set! pc-n (+ pc-n 1)) (eval x pc-here))))
  (if (and (pair? x) (memq (car x) '(define set!))) (set! pc-names (cons x pc-names))) (pc-next (read pc-in) v)))))))
(set! *error-hook* pc-hook) (set-output-port pc-was) (close-output-port pc-out) (close-input-port pc-in)
(let ((o (open-output-file "@.names"))) (for-each (lambda (x) (let ((k (cadr x))) (if (pair? k) (write x o) (let ((v (eval k pc-here))) (if (procedure? v) (write x o) (begin (display "(define " o) (write k o) (display " '" o) (write v o) (display ")" o))))) (newline o))) (reverse pc-names)) (close-output-port o))
(catch #f (gimp-displays-flush))
(let ((o (open-output-file "@.end"))) (write pc-r o) (newline o) (close-output-port o)))'''

OWN = len(re.findall(r'^\(define| \(define', FIRST, re.M))
def level(code):  # where a bracket is missing or one too many: GIMP would only be silent about it. None: all is well
    line, open_ = 1, []; i = 0
    while i < len(code):
        c = code[i]
        if c == '\n': line += 1
        elif c == ';': i = code.find('\n', i) % (len(code) + 1); continue
        elif c == '#' and code[i + 1:i + 2] == '\\': i += 2
        elif c == '"':
            at = line; i += 1
            while i < len(code) and code[i] != '"': line += code[i] == '\n'; i += 1 + (code[i] == '\\')
            if i >= len(code): return f'the text that begins in line {at} has no closing "'
        elif c == '(': open_.append(line)
        elif c == ')':
            if not open_: return f'one closing bracket too many in line {line}'
            open_.pop()
        i += 1
    return f'{len(open_)} closing bracket{"s" * (len(open_) > 1)} missing: the one that was opened in line {open_[-1]} is never closed' if open_ else None

def done(send, code, folder, pid, alive, rest, secs=120):
    """SEND(interpreter, command): hands it to GIMP, False when it takes nothing. (well, what it said)"""
    if q := level(code): return False, f'nothing was done: {q}'
    names = os.path.join(folder, f'gimp-{pid}'); p = os.path.join(folder, f'gimp-{time.time_ns()}'); known = open(names, encoding='utf-8').read() if os.path.exists(names) else ''; before = FIRST + known + '\n'
    with open(p + '.scm', 'w', encoding='utf-8') as f: f.write(before + code + '\n')
    if not send('plug-in-script-fu-eval', ROUND.replace('@', p)): os.remove(p + '.scm'); return None, ''
    end = time.time() + secs
    while not os.path.exists(p + '.end') or not (r := open(p + '.end', encoding='utf-8', errors='replace').read()).endswith('\n'):
        rest()
        if not alive(): return False, 'GIMP has ended in the middle of it'
        if time.time() > end: return False, f'it is still at work after {secs} s'
    said = open(p + '.said', encoding='utf-8', errors='replace').read().rstrip(); new = open(p + '.names', encoding='utf-8', errors='replace').read()
    kept = {m[1]: x for x in new.split('\n')[OWN:] if (m := re.match(r'\(define \(?([^\s()]+)|\(set! ([^\s()]+)', x)) and '#<' not in x}  # behind those of FIRST. The last word on a name counts, and what cannot be written down is left out
    with open(names, 'w', encoding='utf-8') as f: f.write('\n'.join(kept.values()))
    for x in ('.scm', '.said', '.names', '.end'): os.remove(p + x)
    r = r.strip()
    if m := re.match(r'\("pc-no" (\d+) (.*)\)$', r, re.S):
        at = int(m[1]) - count(before); w = re.sub(r'^"(.*?)"', lambda q: q[1].replace('\\"', '"'), m[2], flags=re.S)
        return False, (said + '\n' if said else '') + f'expression {at} ("{piece(code, at)[:80]}"): {w}' + '\nWhat stands before it is done, and all names are still there. Send only the rest anew, put right' * (at > 1)
    return True, '\n'.join(x for x in (said, '' if re.fullmatch(r'""|#[tf]|\((#t)?\)|[a-zA-Z][\w!?*-]*', r) else r) if x)

def pieces(code):  # its expressions, one by one
    out, deep, at, i = [], 0, None, 0
    while i < len(code):
        c = code[i]
        if c == ';': i = code.find('\n', i) % (len(code) + 1); continue
        if at is None and not c.isspace(): at = i
        if c == '"':
            i += 1
            while i < len(code) and code[i] != '"': i += 1 + (code[i] == '\\')
        elif c == '#' and code[i + 1:i + 2] == '\\': i += 2
        elif c == '(': deep += 1
        elif c == ')': deep -= 1
        i += 1
        if at is not None and not deep and (c in ')"' or i >= len(code) or code[i].isspace()): out.append(code[at:i]); at = None
    return out
def count(code): return len(pieces(code))
def piece(code, n): p = pieces(code); return ' '.join(p[n - 1].split()) if 0 < n <= len(p) else ''
