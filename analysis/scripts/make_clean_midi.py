"""Build the analysis MIDI of BWV 582 directly from the Mutopia LilyPond source.

The MIDI published by Mutopia adds organ-registration doublings in its MIDI \\score block
(\\transpose c c' \\right, \\transpose c c' \\left, \\transpose c c, \\pedal, \\transpose c c' \\pedal),
and LilyPond 2.8 merged some of them into the main tracks. Here the MIDI \\score is replaced by one
that holds only the notated staves: right hand, left hand, pedal. Layout-only Scheme settings that
current LilyPond no longer accepts (auto-beam settings, a script property) are dropped; they do not
affect the notes. Needs the PyPI package `lilypond` (LilyPond 2.25 binaries).

Usage: python make_clean_midi.py SOURCE.ly OUTDIR   -> OUTDIR/bwv582_clean.midi (tracks 1 RH, 2 LH, 3 Ped)
"""
import os, re, subprocess, sys

import lilypond

src_path, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(outdir, exist_ok=True)
src = open(src_path, encoding='utf-8').read()
first, last = src.find('\\score {'), src.rfind('\\score {')
body = src[:first]  # headers and music definitions only
body = re.sub(r'#\(define set-script-property.*?\)\)\)\)\n', '', body, flags=re.S)  # layout-only helper
body = '\n'.join(l for l in body.split('\n')
                 if 'auto-beam-setting' not in l and 'set-script-property' not in l)
body += r'''
\score {
   <<
      \new Staff = right { \right }
      \new Staff = left { \context Voice = left \left }
      \new Staff = pedal { \pedal }
   >>
   \midi { \tempo 4 = 72 }
}
'''
ly = os.path.join(outdir, 'bwv582_clean.ly')
open(ly, 'w', encoding='utf-8').write(body)
bindir = str(lilypond.executable().parent)
subprocess.run([f'{bindir}/convert-ly', '-e', ly], check=True, capture_output=True)
r = subprocess.run([f'{bindir}/lilypond', '-o', os.path.join(outdir, 'bwv582_clean'), ly],
                   capture_output=True, text=True, cwd=outdir)
print(r.stderr[-600:])
assert r.returncode == 0, 'LilyPond reported an error'
