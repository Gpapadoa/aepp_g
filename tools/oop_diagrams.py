#!/usr/bin/env python3
"""Δημιουργεί τα διαγράμματα (SVG) του κεφαλαίου 4 (Αντικειμενοστραφής Προγραμματισμός)."""
import os, sys
from PIL import ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

FONT = '/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
FS = 14
_f = ImageFont.truetype(FONT, FS)
_fb = ImageFont.truetype(FONT, FS)
try:
    _fb.set_variation_by_name('Bold')
except Exception:
    pass

def tw(s, bold=False):
    return (_fb if bold else _f).getlength(s) * 1.06

LH = 19      # ύψος γραμμής
PAD = 8

CLASS_FILL = '#e8f5e9'
CLASS_STROKE = '#2e7d32'
OBJ_FILL = '#e3f2fd'
OBJ_STROKE = '#1565c0'

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

class Box:
    def __init__(self, x, y, title, props=(), methods=(), kind='class', w=None):
        self.x, self.y, self.title = x, y, title
        self.props, self.methods, self.kind = list(props), list(methods), kind
        lines = [tw(title, True)] + [tw(p) for p in self.props] + [tw(m) for m in self.methods]
        self.w = w or max(lines) + 2 * PAD
        self.h_title = LH + 2 * 5
        self.h_props = (len(self.props) * LH + 2 * 5) if self.props else 0
        self.h_meth = (len(self.methods) * LH + 2 * 5) if self.methods else 0
        self.h = self.h_title + self.h_props + self.h_meth

    # σημεία σύνδεσης
    def top(self): return (self.x + self.w / 2, self.y)
    def bottom(self): return (self.x + self.w / 2, self.y + self.h)
    def left(self): return (self.x, self.y + self.h / 2)
    def right(self): return (self.x + self.w, self.y + self.h / 2)

    def svg(self):
        fill = CLASS_FILL if self.kind == 'class' else OBJ_FILL
        stroke = CLASS_STROKE if self.kind == 'class' else OBJ_STROKE
        x, y, w = self.x, self.y, self.w
        o = [f'<rect x="{x}" y="{y}" width="{w}" height="{self.h}" fill="white" stroke="{stroke}" stroke-width="1.5" rx="3"/>',
             f'<rect x="{x}" y="{y}" width="{w}" height="{self.h_title}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" rx="3"/>',
             f'<text x="{x + w / 2}" y="{y + 5 + 14}" text-anchor="middle" font-weight="bold">{esc(self.title)}</text>']
        cy = y + self.h_title
        if self.props:
            for i, p in enumerate(self.props):
                o.append(f'<text x="{x + PAD}" y="{cy + 5 + 14 + i * LH}">{esc(p)}</text>')
            cy += self.h_props
            if self.methods:
                o.append(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="{stroke}" stroke-width="1"/>')
        for i, m in enumerate(self.methods):
            o.append(f'<text x="{x + PAD}" y="{cy + 5 + 14 + i * LH}" font-style="italic">{esc(m)}</text>')
        return '\n'.join(o)

def assoc(a, b, label='', lpos=None, anchor='middle'):
    (x1, y1), (x2, y2) = a, b
    o = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#555" stroke-width="1.5"/>']
    if label:
        lx, ly = lpos if lpos else ((x1 + x2) / 2, (y1 + y2) / 2 - 6)
        for i, part in enumerate(label.split('\n')):
            o.append(f'<text x="{lx}" y="{ly + i * 17}" text-anchor="{anchor}" fill="#b71c1c" font-style="italic" '
                     f'paint-order="stroke" stroke="white" stroke-width="4">{esc(part)}</text>')
    return '\n'.join(o)

def generalization(parent, children, gap=28):
    """Σχέση γενίκευσης (κληρονομικότητα): κοίλο τρίγωνο προς την υπερκλάση."""
    px, py = parent.bottom()
    ty = py + 14  # βάση τριγώνου
    bus = py + 14 + gap
    o = [f'<polygon points="{px},{py} {px - 9},{ty} {px + 9},{ty}" fill="white" stroke="#555" stroke-width="1.5"/>',
         f'<line x1="{px}" y1="{ty}" x2="{px}" y2="{bus}" stroke="#555" stroke-width="1.5"/>']
    xs = [c.top()[0] for c in children]
    o.append(f'<line x1="{min(xs + [px])}" y1="{bus}" x2="{max(xs + [px])}" y2="{bus}" stroke="#555" stroke-width="1.5"/>')
    for c in children:
        cx, cy = c.top()
        o.append(f'<line x1="{cx}" y1="{bus}" x2="{cx}" y2="{cy}" stroke="#555" stroke-width="1.5"/>')
    return '\n'.join(o)

def save(name, items, w, h):
    body = '\n'.join(i if isinstance(i, str) else i.svg() for i in items)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'font-family="Open Sans, Arial, sans-serif" font-size="{FS}">\n<rect width="100%" height="100%" fill="white"/>\n{body}\n</svg>\n')
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(svg)

def row(boxes, y, x0, gap):
    x = x0
    for b in boxes:
        b.x, b.y = x, y
        x += b.w + gap
    return x - gap

# ---------- Εικόνα 4.1: γενική μορφή ----------
a = Box(20, 20, 'Όνομα Αντικειμένου 1 (Ρόλος)', ['Ιδιότητα1:', 'Ιδιότητα2:', '...'], ['Μέθοδος1()', 'Μέθοδος2()', '...'], 'object')
b = Box(0, 20, 'Όνομα Αντικειμένου 2 (Ρόλος)', ['Ιδιότητα1:', 'Ιδιότητα2:', '...'], ['Μέθοδος1()', 'Μέθοδος2()', '...'], 'object')
b.x = a.x + a.w + 170
save('4-1.svg', [assoc(a.right(), b.left(), 'είδος συνεργασίας'), a, b], b.x + b.w + 20, a.h + 40)

# ---------- Εικόνα 4.2: αντικείμενα «Αποστολή λουλουδιών» ----------
mama = Box(0, 0, 'Μαμά (Πελάτης)', ['Όνομα: Μαρία', 'Επώνυμο: Πέτρου', 'Διεύθυνση: Λαυρίου 2, Αθήνα'], ['ΚάνειΠαραγγελία()'], 'object')
giorgos = Box(0, 0, 'Γιώργος (Ανθοπώλης)', ['Επωνυμία: Φλόρα ΕΠΕ', 'Όνομα Ιδιοκτήτη: Γιώργος', 'Επώνυμο Ιδιοκτήτη: Παπαδόπουλος',
              'Διεύθυνση: Πηνειού 120, Αθήνα', 'ΑΦΜ: 999888777', 'Τηλέφωνο: 2101234567', 'Email: info@flora.gr',
              'Τραπεζικός Λογαριασμός: GR111222', 'Κωδ Δικ Συν: WorldWideFlower157'], ['ΔέχεταιΠαραγγελία()', 'ΖητάΣυνεργασία()'], 'object')
anna = Box(0, 0, 'Άννα (Πελάτης)', ['Όνομα: Άννα', 'Επώνυμο: Γεωργίου', 'Διεύθυνση: Μοντάνα 4, Ρώμη'], ['ΠαραλαμβάνειΑνθοδέσμη()'], 'object')
tzio = Box(0, 0, 'Τζιοβάνι (Ανθοπώλης)', ['Επωνυμία: Φιόρι ΟΕ', 'Όνομα Ιδιοκτήτη: Τζιοβάνι', 'Επώνυμο Ιδιοκτήτη: Λορέτο',
           'Διεύθυνση: Ρικολέτο 43, Ρώμη', 'ΑΦΜ: 333444555', 'Τηλέφωνο: 062345678', 'Email: info@fiori.it',
           'Τραπεζικός Λογαριασμός: IT556677', 'Κωδ Δικ Συν: WorldWideFlower34'],
           ['ΑποδέχεταιΣυνεργασία()', 'ΑναθέτειΑνθοδεσία()', 'ΑναθέτειΠαράδοση()'], 'object')
anto = Box(0, 0, 'Αντόνιο (Ανθοδέτης)', ['Επωνυμία: Κρεατσιόνε ΕΠΕ', 'Όνομα Ιδιοκτήτη: Αντόνιο', 'Επώνυμο Ιδιοκτήτη: Περότι',
           'Διεύθυνση: Κολοσέο 10, Ρώμη', 'ΑΦΜ: 121212121', 'Τηλέφωνο: 069876543', 'Email: info@creazzione.it',
           'Ειδικότητα: Ανθοδέσμες', 'Ωριαία Αμοιβή: 20'], ['ΕτοιμάζειΑνθοδέσμη()'], 'object')
pepe = Box(0, 0, 'Πέπε (Ταχυμεταφορέας)', ['Επωνυμία: Ράπιντο ΟΕ', 'Όνομα Ιδιοκτήτη: Πέπε', 'Επώνυμο Ιδιοκτήτη: Σαλτόνι',
           'Διεύθυνση: Καρακόλε 67, Ρώμη', 'ΑΦΜ: 454545456', 'Τηλέφωνο: 067895674', 'Email: info@rapido.it',
           'Τύπος: Πόρτα-Πόρτα'], ['ΠαραδίδειΑνθοδέσμη()'], 'object')
G = 110
W1 = row([mama, giorgos], 20, 20, G)
row([anna, tzio], 20 + giorgos.h + 90, 20, G)
tzio.x = giorgos.x
anna.x = mama.x
anto.x, anto.y = tzio.x + tzio.w + G, tzio.y
pepe.x, pepe.y = anto.x, 20
items = [
    assoc((mama.right()[0], mama.y + 40), (giorgos.x, mama.y + 40), 'παραγγελία'),
    assoc(giorgos.bottom(), (giorgos.bottom()[0], tzio.y), 'συνεργασία', ((giorgos.bottom()[0] + 8), (giorgos.bottom()[1] + tzio.y) / 2 + 5), 'start'),
    assoc((tzio.right()[0], tzio.y + 60), (anto.x, tzio.y + 60), 'ανάθεση\nανθοδεσίας', (tzio.right()[0] + G / 2, tzio.y + 48)),
    assoc((tzio.right()[0], tzio.y + 20), (pepe.x, pepe.y + pepe.h - 20), 'ανάθεση\nπαράδοσης', (tzio.right()[0] + G / 2 + 6, tzio.y - 30)),
    assoc((pepe.x, pepe.y + pepe.h - 20), (anna.right()[0], anna.y + 30), ''),
]
# η «παράδοση» από τον Πέπε στην Άννα: γραμμή με σημείο καμπής πάνω από τον Γιώργο θα ήταν πολύπλοκη·
# τη σχεδιάζουμε ως τεθλασμένη κάτω από όλα τα κουτιά.
items.pop()
by = max(tzio.y + tzio.h, anto.y + anto.h) + 30
px = pepe.x + pepe.w + 25
items.append(f'<polyline points="{pepe.right()[0]},{pepe.y + 30} {px},{pepe.y + 30} {px},{by} {anna.bottom()[0]},{by} {anna.bottom()[0]},{anna.y + anna.h}" '
             f'fill="none" stroke="#555" stroke-width="1.5"/>')
items.append(f'<text x="{(px + anna.bottom()[0]) / 2}" y="{by - 6}" text-anchor="middle" fill="#b71c1c" font-style="italic">παράδοση</text>')
items += [mama, giorgos, anna, tzio, anto, pepe]
save('4-2.svg', items, px + 20, by + 20)

# ---------- Εικόνα 4.3: κλάση «Σκύλος» και αντικείμενα ----------
dog = Box(0, 20, 'Σκύλος', ['Όνομα:', 'Ράτσα:', 'Μέγεθος:', 'Ηλικία:', 'Χρώμα:'], ['Τρώω()', 'Κοιμάμαι()', 'Κάθομαι()', 'Τρέχω()'])
dogs = [Box(0, 0, 'Κάντι', ['Ράτσα: Τσιουάουα', 'Μέγεθος: Πολύ μικρό', 'Ηλικία: 1 έτους', 'Χρώμα: Καφέ'], kind='object'),
        Box(0, 0, 'Σούγκαρ', ['Ράτσα: Γουέστ Χάιλαντ Τεριέ', 'Μέγεθος: Μικρό', 'Ηλικία: 6 μηνών', 'Χρώμα: Άσπρο'], kind='object'),
        Box(0, 0, 'Μπρούνο', ['Ράτσα: Σέτλαντ', 'Μέγεθος: Μεσαίο', 'Ηλικία: 4 ετών', 'Χρώμα: Άσπρο-Καφέ'], kind='object'),
        Box(0, 0, 'Γκρέις', ['Ράτσα: Γκόλντεν Ριτρίβερ', 'Μέγεθος: Μεγάλο', 'Ηλικία: 3 ετών', 'Χρώμα: Χρυσό'], kind='object'),
        Box(0, 0, 'Ρούντυ', ['Ράτσα: Γκρέιτ Ντέιν', 'Μέγεθος: Πολύ μεγάλο', 'Ηλικία: 3 ετών', 'Χρώμα: Μαύρο-Άσπρο'], kind='object')]
oy = dog.y + dog.h + 70
W = row(dogs, oy, 20, 18)
dog.x = (W + 20) / 2 - dog.w / 2
items = []
for d in dogs:
    items.append(f'<line x1="{dog.bottom()[0]}" y1="{dog.bottom()[1]}" x2="{d.top()[0]}" y2="{d.top()[1]}" stroke="#999" stroke-width="1.2" stroke-dasharray="5,4"/>')
items += [dog] + dogs
save('4-3.svg', items, W + 20, oy + max(d.h for d in dogs) + 20)

# ---------- Εικόνα 4.5: κλάσεις «Αποστολή λουλουδιών» ----------
pel = Box(20, 60, 'Πελάτης', ['Όνομα:', 'Επώνυμο:', 'Διεύθυνση:', 'Τηλέφωνο:', 'Email:'], ['ΚάνειΠαραγγελία()', 'ΠαραλαμβάνειΑνθοδέσμη()'])
anth = Box(0, 20, 'Ανθοπώλης', ['Επωνυμία:', 'Όνομα Ιδιοκτήτη:', 'Επώνυμο Ιδιοκτήτη:', 'Διεύθυνση:', 'ΑΦΜ:', 'Τηλέφωνο:', 'Email:',
           'Τραπεζικός Λογαριασμός:', 'Κωδ Δικ Συν:'], ['ΔέχεταιΠαραγγελία()', 'ΖητάΣυνεργασία()', 'ΑποδέχεταιΣυνεργασία()', 'ΑναθέτειΑνθοδεσία()', 'ΑναθέτειΠαράδοση()'])
anth.y = 60
tax = Box(0, 0, 'Ταχυμεταφορέας', ['Επωνυμία:', 'Όνομα Ιδιοκτήτη:', 'Επώνυμο Ιδιοκτήτη:', 'Διεύθυνση:', 'ΑΦΜ:', 'Τηλέφωνο:', 'Email:', 'Τύπος:'], ['ΠαραδίδειΑνθοδέσμη()'])
ade = Box(0, 0, 'Ανθοδέτης', ['Επωνυμία:', 'Όνομα Ιδιοκτήτη:', 'Επώνυμο Ιδιοκτήτη:', 'Διεύθυνση:', 'ΑΦΜ:', 'Τηλέφωνο:', 'Email:', 'Ειδικότητα:', 'Ωριαία Αμοιβή:'], ['ΕτοιμάζειΑνθοδέσμη()'])
anth.x = pel.x + pel.w + 150
tax.x, tax.y = pel.x + (pel.w - tax.w) / 2 + 40, anth.y + anth.h + 60
ade.x, ade.y = anth.x + anth.w - ade.w + 60, tax.y
items = [
    assoc((pel.right()[0], pel.y + 30), (anth.x, anth.y + 30), 'παραγγελία'),
    assoc((tax.top()[0], tax.y), (pel.bottom()[0] + 40, pel.y + pel.h), 'παράδοση', (tax.top()[0] + 8, (tax.y + pel.y + pel.h) / 2), 'start'),
    assoc((anth.x, anth.y + anth.h - 40), (tax.right()[0], tax.y + 20), 'ανάθεση παράδοσης', ((anth.x + tax.right()[0]) / 2 + 10, (anth.y + anth.h - 40 + tax.y + 20) / 2 - 8)),
    assoc((ade.top()[0], ade.y), (ade.top()[0], anth.y + anth.h), 'ανάθεση ανθοδεσίας', (ade.top()[0] + 8, (ade.y + anth.y + anth.h) / 2 + 5), 'start'),
    pel, anth, tax, ade]
lx1, lx2 = anth.x + anth.w - 60, anth.x + anth.w + 45
items.insert(0, f'<polyline points="{lx1},{anth.y} {lx1},{anth.y - 40} {lx2},{anth.y - 40} {lx2},{anth.y + 60} {anth.x + anth.w},{anth.y + 60}" fill="none" stroke="#555" stroke-width="1.5"/>')
items.insert(1, f'<text x="{lx2 + 6}" y="{anth.y - 30}" fill="#b71c1c" font-style="italic">συνεργασία</text>')
save('4-5.svg', items, max(ade.x + ade.w, anth.x + anth.w) + 150, ade.y + ade.h + 20)

# ---------- Εικόνα 4.7: κλάσεις γεωμετρικών σχημάτων ----------
sh = [Box(0, 0, 'Τρίγωνο', ['Ύψος:', 'Βάση:', 'Σημείο Χ:', 'Σημείο Υ:', 'Χρώμα:'], ['ΥπολογισμόςΕμβαδού()', 'ΑλλαγήΧρώματος()']),
      Box(0, 0, 'Παραλληλόγραμμο', ['Ύψος:', 'Πλάτος:', 'Σημείο Χ:', 'Σημείο Υ:', 'Χρώμα:'], ['ΥπολογισμόςΕμβαδού()', 'ΑλλαγήΧρώματος()']),
      Box(0, 0, 'Κύκλος', ['Ακτίνα:', 'Σημείο Χ:', 'Σημείο Υ:', 'Χρώμα:'], ['ΥπολογισμόςΕμβαδού()', 'ΑλλαγήΧρώματος()'])]
W = row(sh, 20, 20, 50)
save('4-7.svg', sh, W + 20, max(s.h for s in sh) + 40)

# ---------- Εικόνα 4.9: «Ενοικίαση ταινιών» ----------
pc = Box(20, 20, 'Πελάτης', ['Όνομα:', 'Επώνυμο:', 'Κωδικός:', 'Διεύθυνση:', 'Τηλέφωνο:'], ['ΚάνωΕγγραφή()', 'ΖητώΕίσοδο()', 'ΖητώΕνοικίαση()'])
tn = Box(0, 20, 'Ταινία', ['Τίτλος:', 'Αριθμός:'], ['Ενοικίαση()'])
tn.x = pc.x + pc.w + 160
ks = Box(0, 0, 'Κατάστημα', ['Ονομασία:', 'Διεύθυνση:'], ['ΤαυτοποιώΠελάτη()', 'ΑποθηκεύωΤαινία()'])
ks.x, ks.y = (pc.x + tn.x + tn.w) / 2 - ks.w / 2, pc.y + pc.h + 70
items = [assoc((pc.right()[0], tn.y + 40), (tn.x, tn.y + 40), 'ενοικιάζει'),
         assoc((pc.bottom()[0], pc.y + pc.h), (ks.x, ks.y + 30), 'είναι πελάτης', ((pc.bottom()[0] + ks.x) / 2 - 10, (pc.y + pc.h + ks.y + 30) / 2 + 16), 'end'),
         assoc((tn.bottom()[0], tn.y + tn.h), (ks.right()[0], ks.y + 30), 'αποθηκεύει', ((tn.bottom()[0] + ks.right()[0]) / 2 + 10, (tn.y + tn.h + ks.y + 30) / 2 + 16), 'start'),
         pc, tn, ks]
save('4-9.svg', items, tn.x + tn.w + 40, ks.y + ks.h + 20)

# ---------- Εικόνα 4.10: ιεραρχία «Επαγγελματίας» ----------
ep = Box(0, 20, 'Επαγγελματίας', ['Επωνυμία:', 'Όνομα Ιδιοκτήτη:', 'Επώνυμο Ιδιοκτήτη:', 'Διεύθυνση:', 'ΑΦΜ:', 'Τηλέφωνο:', 'Email:'])
subs = [Box(0, 0, 'Ανθοπώλης', ['Τραπεζικός Λογαριασμός:', 'Κωδ Δικ Συν:'], ['ΔέχεταιΠαραγγελία()', 'ΖητάΣυνεργασία()', 'ΑποδέχεταιΣυνεργασία()', 'ΑναθέτειΑνθοδεσία()', 'ΑναθέτειΠαράδοση()']),
        Box(0, 0, 'Ανθοδέτης', ['Ειδικότητα:', 'Ωριαία Αμοιβή:'], ['ΕτοιμάζειΑνθοδέσμη()']),
        Box(0, 0, 'Ταχυμεταφορέας', ['Τύπος:'], ['ΠαραδίδειΑνθοδέσμη()'])]
W = row(subs, ep.y + ep.h + 80, 20, 50)
ep.x = (W + 20) / 2 - ep.w / 2
save('4-10.svg', [generalization(ep, subs), ep] + subs, W + 20, subs[0].y + max(s.h for s in subs) + 20)

# ---------- Εικόνα 4.11: ιεραρχία γεωμετρικών σχημάτων ----------
gs = Box(0, 20, 'Γεωμετρικό Σχήμα', ['Σημείο Χ:', 'Σημείο Υ:', 'Χρώμα:'], ['ΥπολογισμόςΕμβαδού()', 'ΑλλαγήΧρώματος()'])
subs = [Box(0, 0, 'Τρίγωνο', ['Ύψος:', 'Βάση:'], ['ΥπολογισμόςΕμβαδού()']),
        Box(0, 0, 'Παραλληλόγραμμο', ['Ύψος:', 'Πλάτος:'], ['ΥπολογισμόςΕμβαδού()']),
        Box(0, 0, 'Κύκλος', ['Ακτίνα:'], ['ΥπολογισμόςΕμβαδού()'])]
W = row(subs, gs.y + gs.h + 80, 20, 50)
gs.x = (W + 20) / 2 - gs.w / 2
save('4-11.svg', [generalization(gs, subs), gs] + subs, W + 20, subs[0].y + max(s.h for s in subs) + 20)

# ---------- Εικόνα 4.12: ιεραρχία Μαθηματικών Αντικειμένων ----------
def B(t): return Box(0, 0, t)
ma = B('Μαθηματικό Αντικείμενο'); gsh = B('Γεωμετρικό Σχήμα'); shm = B('Σημείο'); pin = B('Πίνακας')
d2 = B('Δισδιάστατο Σχήμα'); d3 = B('Τρισδιάστατο Σχήμα')
ell = B('Έλλειψη'); kyk = B('Κύκλος'); pol = B('Πολύγωνο'); kyl = B('Κύλινδρος'); sfa = B('Σφαίρα')
par = B('Παραλληλόγραμμο'); tet = B('Τετράγωνο')
L = [70, 160, 250, 340, 430]
row([gsh, shm, pin], L[1], 20, 40)
row([d2, d3], L[2], 20, 220)
row([ell, pol, kyl, sfa], L[3], 20, 40)
kyk.x, kyk.y = ell.x + ell.w / 2 - kyk.w / 2, L[4]
d2.x = (ell.x + pol.x + pol.w) / 2 - d2.w / 2
d3.x = (kyl.x + sfa.x + sfa.w) / 2 - d3.w / 2
gsh.x = (d2.x + d3.x + d3.w) / 2 - gsh.w / 2
shm.x = gsh.x + gsh.w + 50; pin.x = shm.x + shm.w + 40
ma.x, ma.y = (gsh.x + pin.x + pin.w) / 2 - ma.w / 2, 20
par.x, par.y = pol.x + pol.w / 2 - par.w / 2, L[4]
tet.x, tet.y = par.x + par.w / 2 - tet.w / 2, L[4] + 90
items = [generalization(ma, [gsh, shm, pin], 22), generalization(gsh, [d2, d3], 22),
         generalization(d2, [ell, pol], 22), generalization(ell, [kyk], 22), generalization(d3, [kyl, sfa], 22),
         generalization(pol, [par], 22), generalization(par, [tet], 22)]
items += [ma, gsh, shm, pin, d2, d3, ell, kyk, pol, kyl, sfa, par, tet]
save('4-12.svg', items, max(b.x + b.w for b in [pin, sfa]) + 20, tet.y + tet.h + 20)

# ---------- Εικόνα 4.13: κλάσεις «Κατάστημα Κατοικίδιων Ζώων» (χωρίς σχέσεις: η άσκηση ζητά να συνδεθούν) ----------
names = ['Κατάστημα Κατοικίδιων', 'Κατοικίδιο Ζώο', 'Ιστορικό Εμβολίων', 'Φίλος του Ανθρώπου', 'Μικροτσίπ',
         'Σκύλος', 'Γάτα', 'Πτηνό', 'Ψάρι', 'Ιθαγενές', 'Εξωτικό', 'Τροπικό', 'Θαλασσινό']
bx = [B(n) for n in names]
row(bx[0:5], 20, 20, 30); row(bx[5:9], 100, 60, 60); row(bx[9:13], 180, 20, 40)
W = max(b.x + b.w for b in bx)
save('4-13.svg', bx, W + 20, 240)

# ---------- Εικόνα 4.14: «Η Φάρμα των Ζώων» ----------
kz = Box(90, 20, 'Κατοικίδιο Ζώο', ['Όνομα:', 'Ράτσα:', 'Μέγεθος:', 'Ηλικία:', 'Χρώμα:'], ['ΉχοςΖώου()'])
sp = Box(0, 20, 'Σπίτι', ['Οδός:', 'Αριθμός:', 'Περιοχή:', 'ΤΚ:', 'Όροφος:', 'Διαμέρισμα:'])
sp.x = kz.x + kz.w + 160
sk = Box(0, 0, 'Σκύλος', methods=['ΉχοςΖώου()']); ga = Box(0, 0, 'Γάτα', methods=['ΉχοςΖώου()'])
row([sk, ga], kz.y + kz.h + 80, 20, 40)
off = kz.x + kz.w / 2 - (sk.x + ga.x + ga.w) / 2
sk.x += off; ga.x += off
items = [assoc((kz.right()[0], kz.y + 50), (sp.x, kz.y + 50), 'διαμένει'), generalization(kz, [sk, ga]), kz, sp, sk, ga]
save('4-14.svg', items, sp.x + sp.w + 20, sk.y + sk.h + 20)

print('ok')
