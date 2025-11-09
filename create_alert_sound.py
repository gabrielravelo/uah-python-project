# create_alert_sound.py
import numpy as np
import wave
import struct

def create_alert_sound():
    # Parámetros del sonido
    sample_rate = 22050
    duration = 1.0
    samples = int(sample_rate * duration)
    
    # Crear datos de audio (3 beeps)
    t = np.linspace(0, duration, samples)
    sound_data = np.zeros(samples)
    
    # Generar 3 beeps
    for i in range(3):
        start = int(i * 0.3 * sample_rate)
        end = int((i * 0.3 + 0.2) * sample_rate)
        sound_data[start:end] = 0.5 * np.sin(2 * np.pi * 880 * t[start:end])
    
    # Normalizar y convertir a 16-bit
    sound_data = (sound_data * 32767).astype(np.int16)
    
    # Crear archivo WAV
    with wave.open('alert.wav', 'w') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 2 bytes = 16 bits
        wav_file.setframerate(sample_rate)
        
        # Escribir los frames
        for sample in sound_data:
            wav_file.writeframes(struct.pack('<h', sample))
    
    print("Archivo alert.wav creado exitosamente!")

if __name__ == "__main__":
    create_alert_sound()
