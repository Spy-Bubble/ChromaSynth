import cv2
import numpy as np
import mido
import time

# --- 1. CONEXIÓN MIDI ---
output_names = mido.get_output_names()
port_name = None
for name in output_names:
    if "SynthVision" in name: 
        port_name = name; break
if not port_name: 
    if output_names: port_name = output_names[0]
    else: port_name = None

if port_name:
    midi_out = mido.open_output(port_name)
    print(f"Conectado a MIDI: {port_name}")
else:
    print("MODO VISUAL (Sin MIDI)")
    midi_out = None

# --- 2. CONFIGURACIÓN DE LA BANDA (TRÍO) ---
COLOR_CONFIG = {
    # --- BAJO (Amarillo) ---
    'BASS (Amarillo)': { 
        'lower': np.array([20, 69, 43]),
        'upper': np.array([47, 255, 255]),
        'channel': 0,
        # Escala Graves (C2 - B2)
        'scale': [36, 38, 40, 41, 43, 45, 47], 
        'color_draw': (0, 255, 255) # Amarillo visual (BGR)
    },
    
    # --- PAD/ARMONÍA (Azul) ---
    'PAD (Azul)': {
        'lower': np.array([58, 12, 86]),  
        'upper': np.array([151, 255, 187]),
        'channel': 0, 
        # Escala Medias (C3 - B3)
        'scale': [48, 50, 52, 53, 55, 57, 59], 
        'color_draw': (255, 0, 0) # Azul visual (BGR)
    },

    # --- LEAD (Rojo) ---
    'LEAD (Rojo)': {
        'lower': np.array([160, 100, 100]),
        'upper': np.array([179, 255, 255]),
        'channel': 0,
        # Escala Agudos (C4 - C5)
        'scale': [60, 62, 64, 65, 67, 69, 71, 72], 
        'color_draw': (0, 0, 255) # Rojo visual (BGR)
    }
}

# Estado inicial de notas (apagadas)
last_notes = {k: -1 for k in COLOR_CONFIG.keys()}

def get_note(y_norm, scale):
    # Mapea la posición Y (0.0 a 1.0) a un índice de la escala
    idx = int(y_norm * len(scale))
    idx = max(0, min(len(scale) - 1, idx))
    return scale[idx]

def main():
    cap = cv2.VideoCapture(0)
    print("--- SIGNWAVES: TRÍO COMPLETO ---")
    print("Mueve los objetos para crear acordes. 'q' para salir.")

    while True:
        ret, frame = cap.read()
        if not ret: break
        frame = cv2.flip(frame, 1) # Espejo
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        h, w, _ = frame.shape

        # Procesamos cada color por separado
        for name, config in COLOR_CONFIG.items():
            # A. Máscara y Limpieza
            mask = cv2.inRange(hsv, config['lower'], config['upper'])
            mask = cv2.erode(mask, None, iterations=2)
            mask = cv2.dilate(mask, None, iterations=2)

            # B. Buscar Objeto (Contornos)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            object_found = False
            
            if contours:
                # Tomamos el objeto más grande de ese color
                c = max(contours, key=cv2.contourArea)
                if cv2.contourArea(c) > 500: # Filtro de tamaño
                    object_found = True
                    ((x, y), radius) = cv2.minEnclosingCircle(c)
                    
                    # C. Calcular Nota según altura Y
                    y_norm = 1 - (y / h) # Invertir: Arriba=Agudo
                    note = get_note(y_norm, config['scale'])

                    # D. Enviar MIDI si la nota cambió
                    if note != last_notes[name]:
                        if midi_out:
                            # Apagar nota anterior si existía
                            if last_notes[name] != -1:
                                midi_out.send(mido.Message('note_off', note=last_notes[name], channel=config['channel']))
                            # Encender nueva
                            midi_out.send(mido.Message('note_on', note=note, velocity=90, channel=config['channel']))
                        last_notes[name] = note

                    # E. Visuales (Círculo y Texto)
                    cv2.circle(frame, (int(x), int(y)), int(radius), config['color_draw'], 2)
                    cv2.putText(frame, f"{name[0:4]}", (int(x)-20, int(y)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, config['color_draw'], 2)

            # Si el objeto desaparece, apagar su sonido
            if not object_found:
                if last_notes[name] != -1:
                    if midi_out:
                        midi_out.send(mido.Message('note_off', note=last_notes[name], channel=config['channel']))
                    last_notes[name] = -1

        cv2.imshow('SignWaves Trio', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    if midi_out: midi_out.panic()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()