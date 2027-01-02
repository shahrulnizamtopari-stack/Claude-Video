# python3 tools/voice.py voice_in.wav voice_out.wav : adds a 1.3 s pause after "sedia untuk dibakar"
import sys, numpy as np, soundfile as sf
v, s = sf.read(sys.argv[1]); i = int(55.8 * s); n = int(.02 * s); r = np.linspace(1, 0, n); a = v[:i].copy(); b = v[i:].copy(); a[-n:] *= r; b[:n] *= r[::-1]; sf.write(sys.argv[2], np.concatenate([a, np.zeros(int(1.3 * s)), b]), s)
