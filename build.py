#!/usr/bin/env python3
"""Build the storybook: pack illustrations, inject the exact page text, write dist/.

Usage:
  python3 build.py                 # full build (needs ../art/page-01.png ... page-10.png)
  python3 build.py --audio-only    # repack narration/ into narration.bin + narration.js
"""
import base64, io, json, os, re, subprocess, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, 'dist')
ARTDIR = os.path.join(HERE, 'art')
NARRDIR = os.path.join(HERE, 'narration')

# ---------------------------------------------------------------------------
# The ten pages, exactly as written. Do not edit without the original at hand.
# ---------------------------------------------------------------------------
TEXT = [
 "\"Good morning, everyone! I hope you are doing well,\" Dr. Shahd announces with a warm, encouraging smile to the full lecture hall. \"Today, we are going to discuss some interesting topics in Pharmaceutics. Please feel free to ask questions whenever something is unclear.\" Sitting in the front row, Rana sits upright, looking at her lecturer and listening carefully with genuine enthusiasm, while Ahmed sits nearby, deeply focused and taking notes as well.",

 "As Dr. Shahd continues explaining the lecture slides clearly, the atmosphere among other students is quite different. Gharam sits nervously in her chair, continuously shaking her legs. Next to her, Mariam plays with her key ring, looking around the room in a distracted manner. Meanwhile, Rana maintains steady eye contact, nodding with keen understanding, as Ahmed leans forward in his seat nearby, deeply focused on the presentation and writing notes in his notebook. Dr. Shahd pauses gently and asks, \"Now, let's move to the next slide. Is everything clear so far?\"",

 "Rana raises her hand politely and waits until Dr. Shahd gives her permission to speak. \"Excuse me, Doctor. May I ask a question?\" Rana asks. Dr. Shahd smiles brightly, \"Of course, Rana. Go ahead.\" Rana inquires, \"What is the difference between Xylose and Xylitol?\" Dr. Shahd explains patiently, \"That's a very good question! Xylose is a pentose sugar, while Xylitol is a sugar alcohol produced by the hydrogenation of Xylose. So, the main difference is that Xylose is a sugar, whereas Xylitol is its sugar alcohol derivative.\" Nearby, Ahmed listens intently, diligently jotting down notes in his notebook.",

 "\"Oh, I see! Thank you, Doctor. Now the difference is clear,\" Rana says with a relieved smile. Dr. Shahd replies, \"You're welcome! Never hesitate to ask questions. Asking questions is an important part of learning.\" She continues, \"Xylitol is also used as a sweetener in chewing gums and in oral hygiene products such as toothpaste, fluoride tablets, and mouthwashes. Excellent! Now, let me wrap up this first part.\" Rana listens attentively while taking organized notes, and Ahmed sits beside her, staying focused and jotting down key points as well.",

 "Dr. Ahmed takes over the lecture, turning his back toward the class as he looks at the screen. \"Okay, let's continue. As you can see on the screen...\" he says. Gharam hesitantly raises her hand and asks, \"Excuse me, Doctor. Could you explain this point again, please?\" Dr. Ahmed replies, \"Which point?\" Feeling unsure and discouraged, Gharam lowers her hand and says, \"Actually... never mind. I think I understand now.\"",

 "As the session loses momentum, Rana turns to her classmate and asks quietly, \"Do you understand what he's explaining?\" Suddenly, Nada's phone rings aloud in the classroom, drawing attention to her desk. Dr. Ahmed turns toward the room and says, \"Could you please turn your phone off? We are trying to continue the lecture.\" Nada replies apologetically, \"Oh, sorry, Doctor.\"",

 "Right after that interruption, Ahmed speaks up and asks, \"Doctor, is the exam going to be MCQ or written?\" Dr. Ahmed responds firmly, \"We are discussing the lecture now. Please save exam-related questions for later.\" Ahmed nods and replies, \"Okay, Doctor.\"",

 "Nada raises her hand to ask another question: \"Doctor, may I ask something?\" Dr. Ahmed answers, \"Yes, go ahead.\" Nada asks earnestly, \"Why is this lecture important? How can we benefit from this information in our daily lives or future careers?\" Dr. Ahmed gives a brief answer, \"Well, this information is related to your subject, so you should study it.\"",

 "As disengagement spreads across the lecture hall, Mariam talks on her phone at her seat while Ahmed gathers his belongings and exits the hall without permission.",

 "Dr. Ahmed looks at the time and says, \"Unfortunately, we won't be able to finish the lecture today. Time is over. You can complete the remaining slides by yourselves.\" Dr. Ahmed leaves the lecture room, leaving students confused as the session ends without proper closure.",
]

# Where each page breaks into paragraphs: split immediately after each marker.
SPLITS = [
 ['encouraging smile to the full lecture hall.', 'whenever something is unclear."'],
 ['the atmosphere among other students is quite different.', 'continuously shaking her legs.', 'looking around the room in a distracted manner.'],
 ['gives her permission to speak.', 'Rana asks.', 'Go ahead."', 'Xylose and Xylitol?"', 'sugar alcohol derivative."'],
 ['Rana says with a relieved smile.', 'an important part of learning."', 'wrap up this first part."'],
 ['turning his back toward the class as he looks at the screen.', '"Okay, let\'s continue. As you can see on the screen..." he says.', 'explain this point again, please?"', '"Which point?"'],
 ['asks quietly, "Do you understand what he\'s explaining?"', 'drawing attention to her desk.', 'continue the lecture."'],
 ['is the exam going to be MCQ or written?"', 'exam-related questions for later."'],
 ['to ask another question: "Doctor, may I ask something?"', '"Yes, go ahead."', 'in our daily lives or future careers?"'],
 [],
 ['complete the remaining slides by yourselves."'],
]

ALT = [
 "Dr. Shahd welcomes a full lecture hall; Rana listens in the front row while Ahmed takes notes.",
 "Gharam sits anxious, Mariam fiddles with her keys, Rana nods in understanding, Ahmed writes.",
 "Rana raises her hand to ask a question; Dr. Shahd smiles and gives her the floor.",
 "Rana, relieved, thanks Dr. Shahd, who leans in warmly; Ahmed keeps taking notes.",
 "Dr. Ahmed lectures with his back to the class; Gharam's hand goes up, then down.",
 "Rana turns to whisper to a classmate as Nada's phone rings; Dr. Ahmed turns around.",
 "Ahmed asks about the exam and Dr. Ahmed firmly puts the question off.",
 "Nada asks why the lecture matters; Dr. Ahmed answers briefly.",
 "Mariam talks on her phone while Ahmed gathers his things and leaves the hall.",
 "Dr. Ahmed checks his watch and leaves; the students are left confused.",
]


def build_paragraphs():
    pages = []
    for i, text in enumerate(TEXT):
        rest = text
        parts = []
        for cut in SPLITS[i]:
            j = rest.find(cut)
            if j < 0:
                raise SystemExit('split marker not found on page %d: %r' % (i + 1, cut[:60]))
            j += len(cut)
            parts.append(rest[:j].strip())
            rest = rest[j:].strip()
        parts.append(rest)
        assert ' '.join(parts) == text, 'paragraph split altered the text on page %d' % (i + 1)
        pages.append({'k': 'art', 'a': i, 'alt': ALT[i]})
        pages.append({'k': 'text', 'n': i + 1, 'p': parts})
    return pages


def pack_art():
    from PIL import Image
    files = sorted(glob.glob(os.path.join(ARTDIR, 'page-*.png')))
    if len(files) != 10:
        raise SystemExit('expected 10 illustrations in art/, found %d' % len(files))
    blob = bytearray()
    manifest = []
    for f in files:
        im = Image.open(f).convert('RGB')
        w = 1400
        h = round(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'WEBP', quality=84, method=6)
        data = buf.getvalue()
        manifest.append([len(blob), len(data)])
        blob += data
    open(os.path.join(DIST, 'pages.bin'), 'wb').write(bytes(blob))
    print('pages.bin  %d pages, %.1f MB' % (len(manifest), len(blob) / 1e6))
    return manifest


def pack_narration():
    files = sorted(glob.glob(os.path.join(NARRDIR, '*.mp3')))
    amap = {}
    if files:
        blob = bytearray()
        for f in files:
            m = re.search(r'(\d+)', os.path.basename(f))
            if not m:
                continue
            idx = int(m.group(1)) - 1
            data = open(f, 'rb').read()
            amap[str(idx)] = [len(blob), len(data)]
            blob += data
        open(os.path.join(DIST, 'narration.bin'), 'wb').write(bytes(blob))
        print('narration.bin  %d clips, %.1f MB' % (len(amap), len(blob) / 1e6))
    js = '// One entry per spread: index -> [byte offset, byte length] in narration.bin\n'
    js += 'window.AUDIOMAN = ' + json.dumps(amap, sort_keys=True) + ';\n'
    open(os.path.join(DIST, 'narration.js'), 'w').write(js)
    return amap


def write_html(manifest, pages):
    tpl = open(os.path.join(HERE, 'template.html')).read()
    html = tpl.replace('__MANIFEST__', json.dumps(manifest))
    html = html.replace('__PAGES__', json.dumps(pages, ensure_ascii=False))
    open(os.path.join(DIST, 'index.html'), 'w').write(html)
    print('index.html %.1f KB' % (len(html.encode()) / 1024))


def main():
    os.makedirs(DIST, exist_ok=True)
    if '--audio-only' in sys.argv:
        pack_narration()
        return
    pages = build_paragraphs()
    manifest = pack_art()
    pack_narration()
    write_html(manifest, pages)
    for extra in ('.nojekyll', 'README.md'):
        src = os.path.join(HERE, extra)
        if os.path.exists(src):
            open(os.path.join(DIST, extra), 'w').write(open(src).read())
    print('dist/ ready')


if __name__ == '__main__':
    main()
