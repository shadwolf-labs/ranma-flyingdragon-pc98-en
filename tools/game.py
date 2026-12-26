import glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.join(ROOT, 'work')
ZIP = (glob.glob(os.path.join(ROOT, '*[[]HD[]].zip')) or [''])[0]          # never written
def original(name): return open(os.path.join(WORK, 'ja', name), 'rb').read()
def scripts(): return sorted(n for n in os.listdir(os.path.join(WORK, 'ja')) if n.startswith('SCENE_'))
