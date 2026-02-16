import cv2
import mediapipe as mp
import pywinctl as pwc
import ventana_movement
import pyautogui

# Obtener tamaño de pantalla
screen_width, screen_height = pyautogui.size()
mp_hands = mp.solutions.hands
mp_draw  = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
active_window = ventana_movement.get_window_by_pid(pwc.getActiveWindow().getPID())
active_window_initial_pos = (0,0)
cap = cv2.VideoCapture(0)
initial_pos_hook_fingers = [0,0]
window_movement_initialized = False

def detect_hook_gesture(hand_landmarks):
        global initial_pos_hook_fingers
        global active_window_initial_pos
        global window_movement_initialized
        thumb = hand_landmarks.landmark[4]
        index_finger = hand_landmarks.landmark[8]
        # Deteccion de el gancho
        if (abs(thumb.y - index_finger.y) < 0.035) and (abs(thumb.x - index_finger.x) < 0.02) :
            # Si el gancho recien se hace, que se inicializen las variables
            if (not window_movement_initialized):
                active_window_initial_pos = ventana_movement.get_pos_window(active_window)
                initial_pos_hook_fingers[0] = thumb.x
                initial_pos_hook_fingers[1] = thumb.y
                window_movement_initialized = True
                # retorna la misma posicion que tenia la ventana
                return {"is_hook_gesture": True, "new_x_window":active_window_initial_pos[0], "new_y_window":active_window_initial_pos[1]}
            # Obtiene el movimiento que hubo entre la posicion inicial y el movimiento captado en esa iteracion
            diference_since_init = (thumb.x - initial_pos_hook_fingers[0] ,thumb.y - initial_pos_hook_fingers[1])
            # Se escala el movimiento a el tamaño de la pantalla, para que los movimientos se noten
            normalized_diference = (int(diference_since_init[0] * screen_width), int(diference_since_init[1] * screen_height))
            # Se obtiene el movimiento que hará la ventana, relativo a su posicion inicial
            new_pos_relative = ((active_window_initial_pos[0] + normalized_diference[0]), (active_window_initial_pos[1] + normalized_diference[1]))
            return {"is_hook_gesture": True, "new_x_window":new_pos_relative[0], "new_y_window":new_pos_relative[1]}


        else:
            initial_pos_hook_fingers = [0,0]
            window_movement_initialized = False
            return {"is_hook_gesture": False}      

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Voltear para efecto espejo (opcional)
    frame = cv2.flip(frame, 1)

    # Convertir a RGB
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Procesar
    results = hands.process(img_rgb)

    # Si detecta mano(s)
    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            hook_gesture_listener = detect_hook_gesture(hand_lms)
            if (hook_gesture_listener["is_hook_gesture"]):
                ventana_movement.move_window(active_window, hook_gesture_listener["new_x_window"] ,hook_gesture_listener["new_y_window"])

            # Dibujar landmarks
            mp_draw.draw_landmarks(frame, hand_lms, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Detección de manos", frame)

    # Salir con tecla 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()