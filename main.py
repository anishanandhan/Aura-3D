import cv2
from gesture_ml.hand_tracker import HandTracker
from gesture_ml.gesture_recognizer import GestureRecognizer

# Initialize tracker + recognizer
tracker = HandTracker()
recognizer = GestureRecognizer()

current_perfume = 1
device_on = False

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Detect hand landmarks
    landmarks, raw = tracker.get_landmarks(frame)

    detected_gesture = None

    if landmarks:
        # Draw skeleton
        tracker.mp_draw.draw_landmarks(frame, raw, tracker.mp_hands.HAND_CONNECTIONS)

        # Static gesture detection
        static_gesture = recognizer.classify_static(landmarks)

        # Dynamic gesture tracking
        index_finger = landmarks[8]
        recognizer.update_trail(index_finger)
        dynamic_gesture = recognizer.classify_dynamic()

        # -------------------------------
        # PRIORITY: static > dynamic
        # -------------------------------
        if static_gesture:
            detected_gesture = static_gesture
        elif dynamic_gesture:
            detected_gesture = dynamic_gesture

        # -------------------------------
        # EXECUTE GESTURE ACTIONS
        # -------------------------------
        if detected_gesture == "OPEN_PALM":
            device_on = True
            print("DEVICE: ON")

        elif detected_gesture == "FIST":
            device_on = False
            print("DEVICE: OFF")

        elif detected_gesture == "THUMBS_UP" and device_on:
            print("ACTION: SPRAY")

        elif detected_gesture == "THUMBS_DOWN" and device_on:
            print("ACTION: DO NOT SPRAY")

        elif detected_gesture == "ONE_FINGER" and device_on:
            current_perfume = 1
            print("PERFUME SELECTED → 1")

        elif detected_gesture == "TWO_FINGERS" and device_on:
            current_perfume = 2
            print("PERFUME SELECTED → 2")

        elif detected_gesture == "SWIPE_UP" and device_on:
            print(f"SPRAY perfume {current_perfume} (single)")

        elif detected_gesture == "SWIPE_UP_FAST" and device_on:
            print(f"SPRAY perfume {current_perfume} (double)")

        # Show detected gesture on screen
        if detected_gesture:
            cv2.putText(frame, detected_gesture, (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)


    # Display the camera feed
    cv2.imshow("Gesture Control", frame)

    # ESC to exit
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
