"""Sanity-check a rebuilt frame against the original RGB pixels without storing images."""
from hashlib import sha256
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
reference = {
    'Work/Tests/Proof_0000.png': ((622,776), '0709ad49f1b4f5c15f89a4a35c9c0a081f448bab407689ae8efdf5b400dd1086'),
    'Images/CyclesNative.png': ((2488,3106), '4df6837a20de53bf2db639cf92a4065dded3bac8865896ad2d1e241968a0694c'),
    'Images/PathNative_0000.png': ((2488,3106), '4e627197e3e79f7b7e75edf8ecfb0439293bd632f5ecf2b2fad2b2311b0c5edb'),
}

def check(name):
    size, expected = reference[name]
    with Image.open(root/name) as im:
        if im.size != size:
            raise ValueError(f'{name} has size {im.size}, expected {size}')
        rgb = im.convert('RGB')
        if max(hi-lo for lo,hi in rgb.getextrema()) < 20:
            raise ValueError(f'{name} appears blank')
        digest = sha256(rgb.tobytes()).hexdigest()
    print(name, digest, 'MATCH (8-bit RGB)' if digest == expected else 'DIFFERENT (check device, versions and sampling)')

if __name__ == '__main__':
    existing = [n for n in reference if (root/n).is_file()]
    if not existing:
        raise SystemExit('Render a proof or a comparison first.')
    for name in existing:
        check(name)
