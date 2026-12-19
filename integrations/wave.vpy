# vspipe --info wave.vpy -
# Synthetic smoke test. Replace the three source lines with your own RGBS clip.
import vapoursynth as vs
from wave_sr_local.vs import upscale

a = vs.core.std.BlankClip(width=65, height=39, length=3, fpsnum=24, format=vs.RGBS, color=[0.2,0.3,0.4])
b = vs.core.std.BlankClip(clip=a, color=[0.8,0.45,0.3])
source = a + b
upscale(source, scale=2, history=1).set_output()
