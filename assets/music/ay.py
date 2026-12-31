# AY-3-8912 to stereo sound.
import numpy as np, wave

CLK = 1773400
V = np.array([
    0, .0137, .0205, .0291, .0424, .0618, .0847, .1369, .1691, .2647, .3527, .4499, .5704,
    .6873, .8482, 1.
])

def render(R, fps=50.0, sr=44100):
    """R: frames x 14 registers, R13 negative when not written."""
    rate = CLK / 16 / 1.0
    n = int(rate / fps)
    up = 2
    F = len(R)
    per = n * up
    rt = rate * up
    total = int(F / fps * sr)
    mix = np.zeros((total + 8, 2), 'float32')
    cnt = np.zeros(total + 8, 'float32')
    ph = [0., 0., 0.]
    noise = np.random.default_rng(1).integers(0, 2, 1 << 17)
    nph = 0.
    eph = 0.
    sh = 8
    idx = np.arange(per)
    for f in range(F):
        r = R[f]
        out = np.zeros((per, 3), 'float32')
        if r[13] >= 0:
            sh = int(r[13])
            eph = 0.
        q = nph + (idx + 1) / up / (2 * max(r[6] & 31, 1))
        nz = noise[q.astype(int) % len(noise)]
        nph = q[-1]
        ep = max(r[11] | r[12] << 8, 1)
        e = eph + (idx + 1) / up / ep / 16
        eph = e[-1]
        st = e * 16
        cyc = (st // 16).astype(int)
        s = (st % 16).astype(int)
        ev = 15 - s if sh == 8 else (
            s if sh == 12 else np.where(cyc % 2 == 0, 15 -
                                        s, s) if sh == 10 else np.where(cyc == 0, 15 - s, 0))
        for c in range(3):
            p = max(r[c * 2] | r[c * 2 + 1] << 8, 1)
            t = ph[c] + (idx + 1) / up / p
            sq = (t % 1 < .5)
            ph[c] = t[-1] % 1
            on = (sq | bool(r[7] >> c & 1)) & ((nz == 1) | bool(r[7] >> (3 + c) & 1))
            v = V[ev] if r[8 + c] & 16 else V[r[8 + c] & 15]
            out[:, c] = on * v
        k = ((f + idx / per) / fps * sr).astype(int)
        k0 = k[0]
        k = k - k0
        n1 = k[-1] + 1
        cnt[k0:k0 + n1] += np.bincount(k, minlength=n1)
        for ch, w in ((0, (.8, .75, .55)), (1, (.8, .45, .75))):
            mix[k0:k0 + n1, ch] += np.bincount(k, out @ np.array(w), minlength=n1)
    m = (mix / np.maximum(cnt, 1)[:, None])[:total]
    from scipy.signal import butter, sosfilt
    m = sosfilt(butter(1, 30, 'hp', fs=sr, output='sos'), m, axis=0)
    m = sosfilt(butter(1, 9000, fs=sr, output='sos'), m, axis=0)
    return m / np.abs(m).max() * .89

def save(fn, m, sr=44100):
    w = wave.open(fn, 'wb')
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((m * 32767).astype('<i2').tobytes())
