#!/usr/bin/env python3
"""Sound-effects bed for gas-video (assets/sfx.wav). Synth palette copied from ecrl-video; times from beats.json."""
import json, os, sys, wave, importlib.util
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "..", "ecrl-video", "tools", "make_sfx.py")).read()
lib = src.split("for sid, st in SC.items():")[0]           # synth functions only
lib = lib.replace('os.path.join(ROOT, "assets", "beats.json")', repr(os.path.join(ROOT, "assets", "beats.json")))
g = {"__file__": __file__}; exec(lib, g)
b, SC, put, B = g["b"], g["SC"], g["put"], g["B"]
whoosh, pop, tick, ching, impact, ding, drain, pulse, buzzer, coins, rumble, slide = (g[k] for k in
    "whoosh pop tick ching impact ding drain pulse buzzer coins rumble slide".split())
F = 0.033
for sid, st in SC.items():
    if st > 0: put(whoosh(), st - .2, 0.45)
# hook
put(impact(.5), .02, .7)
for k in range(6): put(tick(1700 + 80 * k), .05 + k * .05, .4)
put(pop(), b["t_24"] + F, .7); put(drain(.8), b["t_perl"], .5); put(impact(.6), b["t_perl"] + .2 + F, .9)
# peta
put(rumble(1.4), SC["peta"] + .1, .35); put(drain(.7), b["t_kur"] + .1, .45)
for k in ("t_bat", "t_bin", "t_sum"): put(pop(), b[k] + F, .7); put(pulse(), b[k] + .05, .4)
put(impact(.45), b["t_dulu"] + F, .7)
# tuduh
put(pop(), b["t_tuduh"] + F, .7); put(slide(.4), b["t_jual"], .6); put(impact(.7), b["t_tanpa"] + .2 + F, 1.0); put(ding(), b["t_naf"] + .05, .5)
# kecil
put(pop(), b["t_dip"] + F, .6)
for k in range(3): put(tick(2000 + 120 * k), b["t_kur2"] + k * .1 + F, .6)
put(buzzer(.25), b["t_2"] + .05, .25); put(whoosh(.4), b["t_lampu"] - .3, .4); put(ding(), b["t_padam"] + .1, .45)
# pulih
for k in range(18): put(tick(1400 + 40 * k), b["t_18"] + k * .055 + F, .55)
put(impact(.4), b["t_18"] + 1.0, .5); put(pop(), b["t_12"] + F, .7); put(ding(), b["t_dib"] + .1, .6); put(pulse(), b["t_sen"], .7)
# sindir
put(slide(.4), SC["sindir"] + .05, .6); put(pop(), b["t_bek"] + F, .6); put(pop(), b["t_ind2"] - .3 + F, .6); put(impact(.35), b["t_duit"] + F, .5)
# siapa
put(impact(.4), SC["siapa"] + .05, .6); put(whoosh(.35), b["t_bergan"] - .2, .4)
put(pop(), b["t_gas3"] - .1 + F, .7); put(coins(), b["t_duit2"] - .1, .6)
for k in range(3): put(tick(1800 + 100 * k), b["t_kon"] + k * .2 + F, .6)
put(impact(.6), b["t_tamat"] + .2 + F, .9)
# malaysia
put(pop(), b["t_gas4"] + F, .7); put(pop(), b["t_air"] + F, .7); put(whoosh(.4), b["t_tam"] - .5, .4)
# kuasa
put(pop(), b["t_rund"] + F, .5); put(slide(.6), b["t_paip5"], .7); put(pop(), b["t_paip5"] + F, .8); put(impact(.9), b["t_kuasa"] + .2 + F, 1.1)
# komen
put(pop(), SC["komen"] + .1 + F, .6); put(pop(), SC["komen"] + .35 + F, .6); put(ding(), b["t_men5"] + .1, .8)
out = g["out"]; pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(g["SR"])
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)
