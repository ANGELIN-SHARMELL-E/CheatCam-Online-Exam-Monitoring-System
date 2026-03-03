import cv2
import time
import datetime
import os

# audio support: prefer playsound, fallback to winsound on Windows
try:
    from playsound import playsound
except ImportError:
    import winsound
    def playsound(sound, block=True):
        # winsound is synchronous by default; emulate non-blocking
        flags = winsound.SND_FILENAME
        if not block:
            flags |= winsound.SND_ASYNC
        winsound.PlaySound(sound, flags)

# Initialize camera and classifier
cap = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# Create folders
if not os.path.exists("logs"):
    os.makedirs("logs")
evidence_path = "logs/evidence"
if not os.path.exists(evidence_path):
    os.makedirs(evidence_path)

# Create/open log file
log_file = open("logs/session_log.txt", "a")

# Initialize timers and counters
cheat_count = 0
start_time = time.time()
last_face_time = time.time()
alert_cooldown = 3  # seconds
last_alert_time = 0

# For still frame detection
still_start_time = None
last_position = None

# For "looking away" and warning tracking
looking_away_start = None
last_warning_count = 0
warning_timer_start = None
show_warning = False

def log_event(event_type, frame=None):
    global cheat_count, last_alert_time
    cheat_count += 1
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    log_file.write(f"{timestamp} - {event_type}\n")
    log_file.flush()

    if frame is not None:
        filename = f"{evidence_path}/{timestamp.replace(':','_')}_{event_type}.jpg"
        cv2.imwrite(filename, frame)

    if time.time() - last_alert_time > alert_cooldown:
        try:
            playsound("alert.wav", block=False)
        except:
            pass
        last_alert_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)
    status = "No Face Detected"
    color = (0, 0, 255)
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")

    if len(faces) == 1:
        last_face_time = time.time()
        (x, y, w, h) = faces[0]
        face_center = x + w // 2
        face_height = h
        frame_center = frame.shape[1] // 2
        distance_from_center = abs(face_center - frame_center)

        current_position = (x, y, w, h)

        # Still frame detection
        if last_position is not None:
            dx = abs(current_position[0] - last_position[0])
            dy = abs(current_position[1] - last_position[1])
            dw = abs(current_position[2] - last_position[2])
            dh = abs(current_position[3] - last_position[3])

            if dx < 5 and dy < 5 and dw < 5 and dh < 5:
                if still_start_time is None:
                    still_start_time = time.time()
                elif time.time() - still_start_time > 10:
                    status = "Cheating: No Movement"
                    color = (0, 0, 255)
                    log_event("No_Movement", frame)
            else:
                still_start_time = None
        else:
            still_start_time = None

        last_position = current_position

        if face_height < 100:
            status = "Cheating: Head Down"
            color = (0, 0, 255)
            log_event("Head_Down", frame)

        elif distance_from_center > 120:
            if looking_away_start is None:
                looking_away_start = time.time()
            elif time.time() - looking_away_start > 5:
                status = "Please focus on the screen!"
                color = (0, 165, 255)
                log_event("Long_Look_Away", frame)
            else:
                status = "Cheating: Looking Away"
                color = (0, 0, 255)
                log_event("Looking_Away", frame)
        else:
            looking_away_start = None
            if "Cheating" not in status:
                status = "All Good"
                color = (0, 255, 0)

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

    elif len(faces) > 1:
        status = "Cheating: Multiple Faces"
        color = (0, 0, 255)
        log_event("Multiple_Faces", frame)

    elif time.time() - last_face_time > 2:
        status = "Cheating: No Face for 2+ Sec"
        color = (0, 0, 255)
        log_event("No_Face", frame)

    # Warning every 200 cheats — show warning message for 3 seconds
    if cheat_count >= 200 and cheat_count % 200 == 0 and cheat_count != last_warning_count:
        last_warning_count = cheat_count
        warning_timer_start = time.time()
        show_warning = True
        print(f"⚠️ Warning: Cheat Count = {cheat_count}")

    if show_warning and warning_timer_start and time.time() - warning_timer_start <= 3:
        cv2.putText(frame, f"⚠️ Warning: Cheat Count = {cheat_count}", (50, frame.shape[0] - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 3)
    elif show_warning and warning_timer_start and time.time() - warning_timer_start > 3:
        show_warning = False

    # Auto-terminate session at 600 cheats
    if cheat_count >= 600:
        end_text = "❌ Session Ended: Max cheat count (600) reached"
        cv2.putText(frame, end_text, (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.imshow("CheatCam Lite", frame)
        cv2.waitKey(3000)
        break

    # Time display
    elapsed = int(time.time() - start_time)
    elapsed_str = f"Time: {elapsed // 60:02d}:{elapsed % 60:02d}"

    # Overlays
    cv2.putText(frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    cv2.putText(frame, f"Cheat Count: {cheat_count}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 255), 2)
    cv2.putText(frame, elapsed_str, (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.putText(frame, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), (20, 130),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    cv2.imshow("CheatCam Lite", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        screenshot_name = f"logs/screenshot_{timestamp.replace(':','_')}.jpg"
        cv2.imwrite(screenshot_name, frame)
        print(f"Screenshot saved: {screenshot_name}")

# Final summary in log
log_file.write(f"\nSession Ended: {datetime.datetime.now()}\n")
log_file.write(f"Total Cheats Detected: {cheat_count}\n\n")
log_file.close()

cap.release()
cv2.destroyAllWindows()