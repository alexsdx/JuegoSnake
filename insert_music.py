import wave
import struct
import math
import os

# Genera un WAV simple con una melodía corta y lo guarda como custom_bg_music.wav
out_path = os.path.join(os.path.dirname(__file__), 'custom_bg_music.wav')

sample_rate = 22050
duration = 6.0  # segundos
amplitude = 16000
# Melodía: secuencia de pares (freq, length_ratio)
melody = [
    (440.0, 0.5), (494.0, 0.5), (523.25, 0.5), (659.25, 1.0),
    (523.25, 0.5), (494.0, 0.5), (440.0, 1.0)
]

# Construir frames
frames = []

# Total samples based on duration
total_samples = int(sample_rate * duration)
# Compute samples per melody note proportional to its length ratios
total_ratio = sum(r for _, r in melody)

pos = 0
for freq, ratio in melody:
    note_samples = int((ratio / total_ratio) * total_samples)
    for i in range(note_samples):
        t = i / sample_rate
        # Añadir un poco de envolvente para que no haga click
        env = 1.0
        # simple linear fade in/out 10% of note
        fade = int(0.1 * note_samples)
        if i < fade:
            env = i / fade
        elif i > note_samples - fade:
            env = (note_samples - i) / fade
        sample = amplitude * env * math.sin(2 * math.pi * freq * t)
        frames.append(struct.pack('<h', int(sample)))
    pos += note_samples

# Si faltan muestras, rellenar con silencio
if len(frames) < total_samples:
    for _ in range(total_samples - len(frames)):
        frames.append(struct.pack('<h', 0))

with wave.open(out_path, 'wb') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sample_rate)
    wf.writeframes(b''.join(frames))

print(f'Archivo generado: {out_path}')
