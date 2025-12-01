import cv2
import numpy as np

def nothing(_): pass

cap = cv2.VideoCapture(0)
cv2.namedWindow("Calibracion")

# Crear deslizadores para H, S, V (Min y Max)
cv2.createTrackbar("H Min", "Calibracion", 0, 179, nothing)
cv2.createTrackbar("S Min", "Calibracion", 100, 255, nothing) 
cv2.createTrackbar("V Min", "Calibracion", 100, 255, nothing)
cv2.createTrackbar("H Max", "Calibracion", 179, 179, nothing)
cv2.createTrackbar("S Max", "Calibracion", 255, 255, nothing)
cv2.createTrackbar("V Max", "Calibracion", 255, 255, nothing)

print("Instrucciones: Mueve los deslizadores hasta que SOLO tu objeto sea BLANCO.")

while True:
    _, frame = cap.read()
    frame = cv2.flip(frame, 1)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    h_min = cv2.getTrackbarPos("H Min", "Calibracion")
    s_min = cv2.getTrackbarPos("S Min", "Calibracion")
    v_min = cv2.getTrackbarPos("V Min", "Calibracion")
    h_max = cv2.getTrackbarPos("H Max", "Calibracion")
    s_max = cv2.getTrackbarPos("S Max", "Calibracion")
    v_max = cv2.getTrackbarPos("V Max", "Calibracion")

    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])

    mask = cv2.inRange(hsv, lower, upper)
    result = cv2.bitwise_and(frame, frame, mask=mask)

    cv2.imshow("Calibracion", result) # Muestra el objeto aislado
    cv2.imshow("Mascara (Blanco/Negro)", mask) # Muestra lo que ve la PC

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print(f"VALORES FINALES: Lower={lower}, Upper={upper}")
        break

cap.release()
cv2.destroyAllWindows()