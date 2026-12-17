"""Generate post/text.json (titles, verified quotations, captions, grades) for all films.
Text is taken verbatim from research/onscreen_text_verified.md.
Layout per film with N shots: title@1, caption1@2, quote1@3, caption2@4, quote2@N-1, caption3@N.
usage: python make_text.py  (reads out/shots/NN.json when present to know shot counts)"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

T = {
 '01': dict(title='The Great Pyramid of Khufu', sub='Giza · c. 2560 BCE',
   q=[("For the making of the pyramid itself\nthere passed a period of twenty years.", 'Herodotus, Histories 2.124 (tr. G. C. Macaulay 1890)'),
      ("…so many idle and frivolous pieces of ostentation of their resources,\non the part of the monarchs of that country.", 'Pliny, Natural History 36.16 (tr. Bostock & Riley 1855)')],
   c=["Built for King Khufu; the world's tallest structure for some 3,800 years.",
      "Originally about 146.6 metres high; sides aligned within minutes of arc of true north.",
      "Cased in fine white Tura limestone, ferried to Giza by boat."],
   grade=dict(lift=[0.012, 0.008, 0.0], gain=[1.03, 1.0, 0.93], saturation=1.12, contrast=1.16, bloom=0.16, vignette=0.25, grain=0.012)),
 '02': dict(title='The Hanging Gardens of Babylon', sub='Babylon, as Greek writers describe · c. 580 BCE',
   q=[("…what was called a pensile paradise… This he did to please his queen,\nbecause she had been brought up in Media, and was fond of a mountainous situation.", 'Josephus quoting Berossus, Against Apion 1.141 (tr. W. Whiston 1737)'),
      ("The checkered foundations, which are hollowed out, are covered so deep with earth\nthat they admit of the largest of trees…", 'Strabo, Geography 16.1.5 (tr. H. L. Jones 1930)')],
   c=["Greek writers describe brick terraces sealed with reed, bitumen and lead beneath deep soil.",
      "Ancient writers say machines lifted Euphrates water continually to the top terraces.",
      "No surviving Babylonian text mentions them; one theory places them at Nineveh."],
   grade=dict(lift=[0.015, 0.008, 0.0], gain=[1.04, 0.99, 0.9], saturation=1.1, contrast=1.14, bloom=0.2, vignette=0.28, grain=0.013)),
 '03': dict(title='The Statue of Zeus at Olympia', sub='Pheidias · c. 430 BCE',
   q=[("The god sits on a throne, and he is made of gold and ivory.\nOn his head lies a garland which is a copy of olive shoots.", 'Pausanias, Description of Greece 5.11.1 (tr. W. H. S. Jones 1926)'),
      ("…if Zeus arose and stood erect he would unroof the temple.", 'Strabo, Geography 8.3.30 (tr. H. L. Jones 1927)')],
   c=["An estimated 12 metres tall: ivory flesh, gold drapery, over a wooden core.",
      "A shallow pool of olive oil protected the ivory from Olympia's marshy damp.",
      "Excavated beside the temple: Pheidias' workshop, and a cup inscribed 'I belong to Pheidias'."],
   grade=dict(lift=[0.01, 0.006, 0.0], gain=[1.04, 1.0, 0.92], saturation=1.08, contrast=1.18, bloom=0.26, vignette=0.32, grain=0.014, bloom_threshold=0.72)),
 '04': dict(title='The Temple of Artemis', sub='Ephesus · 4th–3rd century BCE',
   q=[("…when I saw the house of Artemis that mounted to the clouds,\nthose other marvels lost their brilliancy…", 'Antipater of Sidon, Greek Anthology 9.58 (tr. W. R. Paton 1917)'),
      ("Lo, apart from Olympus, the Sun never looked on aught so grand.", 'Antipater of Sidon, Greek Anthology 9.58 (tr. W. R. Paton 1917)')],
   c=["Pliny counts 127 columns, each sixty feet, about 18 metres, tall.",
      "Burned by Herostratus in 356 BCE; rebuilt on the same site, raised higher.",
      "Pliny: thirty-six columns had sculpted drums, one carved by Scopas."],
   grade=dict(lift=[0.012, 0.006, 0.0], gain=[1.05, 0.99, 0.9], saturation=1.1, contrast=1.15, bloom=0.2, vignette=0.26, grain=0.012)),
 '05': dict(title='The Mausoleum at Halicarnassus', sub='Halicarnassus (Bodrum) · c. 350 BCE',
   q=[("…the Mausoleum, a work so remarkable that it is classed\namong the Seven Wonders of the World.", 'Vitruvius, On Architecture 2.8.11 (tr. M. H. Morgan 1914)'),
      ("The one at Halicarnassus was made for Mausolus, king of the city…\nthe Romans… call remarkable tombs in their country 'Mausolea.'", 'Pausanias, Description of Greece 8.16.4 (tr. W. H. S. Jones 1933)')],
   c=["The word 'mausoleum' comes from Mausolus, the Carian ruler it was built for.",
      "Thirty-six Ionic columns ringed the tomb; above rose a 24-step pyramid.",
      "Pliny names four sculptors, one per side: Scopas, Bryaxis, Timotheus, Leochares."],
   grade=dict(lift=[0.01, 0.008, 0.004], gain=[1.03, 1.0, 0.94], saturation=1.1, contrast=1.14, bloom=0.18, vignette=0.25, grain=0.012)),
 '06': dict(title='The Colossus of Rhodes', sub='Helios · c. 280 BCE',
   q=[("To thee, O Sun, the people of Dorian Rhodes set up this bronze statue\nreaching to Olympus, when they had pacified the waves of war…", 'Greek Anthology 6.171 (tr. W. R. Paton 1916)'),
      ("Few men can clasp the thumb in their arms,\nand its fingers are larger than most statues.", 'Pliny, Natural History 34.41 (tr. Bostock & Riley 1855)')],
   c=["Seventy cubits of bronze, about 33 metres: the tallest statue of its age.",
      "Funded by selling the siege engines Demetrius abandoned in 304 BCE.",
      "Pliny says it stood just 56 years before an earthquake threw it down."],
   grade=dict(lift=[0.014, 0.006, 0.0], gain=[1.05, 0.99, 0.9], saturation=1.12, contrast=1.15, bloom=0.24, vignette=0.26, grain=0.012)),
 '07': dict(title='The Pharos of Alexandria', sub='Alexandria · c. 280 BCE',
   q=[("This was an offering made by Sostratus of Cnidus, a friend of the kings,\nfor the safety of mariners, as the inscription says.", 'Strabo, Geography 17.1.6 (tr. H. L. Jones 1932)'),
      ("…by the light of its fires at night, to give warning to ships,\nof the neighbouring shoals, and to point out to them the entrance of the harbour.", 'Pliny, Natural History 36.83 (tr. Bostock & Riley 1855)')],
   c=["Estimated at over 100 metres, among the tallest buildings of the ancient world.",
      "Josephus claims its fire was seen 300 stadia, some 55 km, out to sea.",
      "'Pharos' became the word for lighthouse: French phare, Italian and Spanish faro."],
   grade=dict(lift=[0.0, 0.006, 0.014], gain=[1.03, 1.0, 0.96], saturation=1.08, contrast=1.16, bloom=0.3, vignette=0.3, grain=0.014, bloom_threshold=0.7)),
 '08': dict(title='The Walls of Babylon', sub='The Ishtar Gate · c. 575 BCE',
   q=[("I have set eyes on the wall of lofty Babylon\non which is a road for chariots…", 'Antipater of Sidon, Greek Anthology 9.58 (tr. W. R. Paton 1917)'),
      ("…a wall fifty royal cubits in thickness and two hundred cubits in height.", 'Herodotus, Histories 1.178 (tr. G. C. Macaulay 1890)')],
   c=["Not lapis lazuli: the blue is glazed brick, fired in kilns.",
      "About 120 glazed lions lined the Processional Way to the Ishtar Gate.",
      "Herodotus gives walls 200 royal cubits, about 100 m, high; reality was far lower."],
   grade=dict(lift=[0.01, 0.006, 0.0], gain=[1.03, 1.0, 0.95], saturation=1.12, contrast=1.15, bloom=0.2, vignette=0.26, grain=0.012)),
}


def layout(wid, n):
    d = T[wid]
    its = [dict(type='title', shot=1, at=1.6, dur=6.5, text=d['title'], sub=d['sub'])]
    plan = [('c', 0, 2), ('q', 0, 3), ('c', 1, 4), ('q', 1, n - 1), ('c', 2, n)]
    if n <= 5:
        plan = [('c', 0, 2), ('q', 0, 3), ('c', 1, 3), ('q', 1, 4), ('c', 2, 5)]
    used = {}
    for kind, k, shot in plan:
        shot = max(1, min(n, shot))
        at = 1.0 + used.get(shot, 0) * 5.5
        used[shot] = used.get(shot, 0) + 1
        if kind == 'c':
            its.append(dict(type='caption', shot=shot, at=at, dur=5.5, text=d['c'][k]))
        else:
            txt, cite = d['q'][k]
            its.append(dict(type='quote', shot=shot, at=at, dur=7.0, text=txt, cite=cite))
    return dict(grade=d['grade'], items=its)


out = {}
for wid in T:
    p = os.path.join(ROOT, 'out', 'shots', '%s.json' % wid)
    n = len(json.load(open(p))) if os.path.exists(p) else 6
    out[wid] = layout(wid, n)
json.dump(out, open(os.path.join(HERE, 'text.json'), 'w'), indent=1, ensure_ascii=False)
print('text.json written for', list(out))
