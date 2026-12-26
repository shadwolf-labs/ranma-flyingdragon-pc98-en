"""Test copy whose New Game goes straight to one function of a scene: python -X utf8 tools/jump.py SCENE FUNCTION [ja|en] -> work/jump/<version>_<SCENE>_<FUNCTION>.
Both hexadecimal; FUNCTION = its address in the JAPANESE file, e.g. 11 3882 = the scene with the first fight (Ryoga). Only the copy is changed: where SCENE_10 enters
Ranma's room (call of scene 14) it calls this function; again and again (many scenes play one stage per call). Start with the scene around a fight, not
with scene 5 itself. Ryoga starts the game as P-chan (array 80, person 17h, set in SCENE_01); the copy makes him human, or his face is drawn on the pig and
the game hangs with garbage (the original too). Other people or flags may need the same care."""
import os, shutil, struct, sys
import game, script
OLD = bytes.fromhex('7c30000090' '623014300066')        # clear a flag; call scene 14, function 0
def make(scene, func, v='ja'):
    t = os.path.join(game.WORK, 'jump', f'{v}_{scene:02X}_{func:x}'); shutil.copytree(os.path.join(game.WORK, v), t, dirs_exist_ok=True)
    f = os.path.join(t, 'SCENE_10.COM'); b = open(f, 'rb').read(); assert b.count(OLD) == 1
    p = b.index(OLD); open(f, 'wb').write(b.replace(OLD, bytes([0x62, 0x30, scene, 0x30, 0, 0x66, 0x64]) + struct.pack('<H', p) + b'\x30\0'))        # call (scene, 0); go back to the call
    f = os.path.join(t, 'SCENE_01.COM'); b = open(f, 'rb').read(); o = bytes.fromhex('7c3001107980'); assert b.count(o) == 1; open(f, 'wb').write(b.replace(o, bytes.fromhex('7c3000107980')))
    n = f'SCENE_{scene:02X}.COM'; f = os.path.join(t, n); b = bytearray(open(f, 'rb').read())
    ja = sorted(script.Reader(game.original(n)).run().func); new = sorted(script.Reader(bytes(b)).run().func); assert len(ja) == len(new)
    b[:2] = struct.pack('<H', new[ja.index(func)]); open(f, 'wb').write(b); return t                                    # function 0 = the wanted one
if __name__ == '__main__': print(make(int(sys.argv[1], 16), int(sys.argv[2], 16), (sys.argv[3:] or ['ja'])[0]))
