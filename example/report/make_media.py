#!/usr/bin/env python3
"""Makes the made-up figures and movie of the example report (numpy, matplotlib, ffmpeg).

  python3 make_media.py            writes media/ next to this file

Nothing here is a simulation: a sum of random waves stands in for a field, so the
example shows every kind of figure the site has without any data.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / 'media'
L, N = 24.0, 256                                     # box size in Mm, cells
x = np.linspace(0, L, N, endpoint=False)
X, Y = np.meshgrid(x, x)
rng = np.random.default_rng(7)
K = [(kx, ky) for kx in range(-12, 13) for ky in range(-12, 13) if 0 < kx * kx + ky * ky <= 144]
AMP = {k: rng.normal() / (1 + (k[0] ** 2 + k[1] ** 2) / 9) for k in K}
PHASE = {k: rng.uniform(0, 2 * np.pi) for k in K}
SPEED = {k: rng.normal() for k in K}


def field(t=0.0, kmax=12):
    f = np.zeros_like(X)
    for (kx, ky), a in AMP.items():
        if kx * kx + ky * ky <= kmax * kmax:
            f += a * np.cos(2 * np.pi * (kx * X + ky * Y) / L + PHASE[kx, ky] + SPEED[kx, ky] * t)
    return 300 * f / 4                               # "B_z in G"


def frame(f, path, title, size=4.2, dpi=110):
    fig, ax = plt.subplots(figsize=(size, size * 0.86), dpi=dpi)
    im = ax.imshow(f, origin='lower', extent=(0, L, 0, L), cmap='RdBu_r', vmin=-300, vmax=300)
    fig.colorbar(im, ax=ax, label='$B_z$ [G]', shrink=0.85)
    ax.set_xlabel('x [Mm]')
    ax.set_ylabel('y [Mm]')
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    small(path)


def small(path):
    """A 256-colour palette: a third of the size, and the same to the eye."""
    Image.open(path).convert('RGB').quantize(256).save(path, optimize=True)


def main():
    OUT.mkdir(exist_ok=True)
    frame(field(), OUT / 'bz.png', '$B_z$ at z = 0, t = 0')
    # Two "resolutions" and two "solvers": the same field with fewer waves, or shifted in time.
    frame(field(kmax=5), OUT / 'bz.coarse.png', 'coarse grid')
    frame(field(kmax=12), OUT / 'bz.fine.png', 'fine grid')
    frame(field(t=0.3), OUT / 'bz.solver_a.png', 'solver A, t = 1')
    frame(field(t=0.36), OUT / 'bz.solver_b.png', 'solver B, t = 1')

    z = np.linspace(-2, 10, 200)
    fig, ax = plt.subplots(figsize=(8, 3), dpi=110)
    for name, h in (('run A', 0.30), ('run B', 0.24)):
        T = 4.5e3 + 1e6 / (1 + np.exp(-(z - 2.2) / h)) + 2e3 * np.exp(-((z - 0.8) / 0.6) ** 2)
        ax.semilogy(z, T, label=name)
    ax.set_xlabel('z [Mm]')
    ax.set_ylabel('⟨T⟩ [K]')
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / 'profile.png')
    plt.close(fig)
    small(OUT / 'profile.png')

    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(np.linspace(0, 2, 48)):
            frame(field(t), Path(tmp) / f'f{i:03d}.png', f'$B_z$ at z = 0, t = {t:.2f}', dpi=80)
        subprocess.run([shutil.which('ffmpeg'), '-y', '-loglevel', 'error', '-framerate', '12',
                        '-i', f'{tmp}/f%03d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                        '-c:v', 'libx264', '-crf', '28', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                        str(OUT / 'bz.mp4')], check=True)
    print('wrote', ', '.join(sorted(p.name for p in OUT.iterdir())))


if __name__ == '__main__':
    main()
