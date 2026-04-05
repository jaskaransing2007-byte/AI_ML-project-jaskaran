import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Standard mediapipe solutions initialization
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

def calculate_angle(a, b, c):
    """
    Calculates the angle between three points.
    a: (x, y) - first point (e.g., shoulder)
    b: (x, y) - midpoint (e.g., elbow)
    c: (x, y) - end point (e.g., wrist)
    """
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    
    # Calculate radians using arctan2
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    if angle > 180.0:
        angle = 360 - angle
        
    return angle

def main():
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return
        
    # Set resolution to 1280x720 for better visibility
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    
    # Counter variables
    counter = 0
    stage = None # "up" or "down"
    feedback = "Good Form"
    feedback_color = (0, 255, 0) # Green for good form
    mode = "BICEP CURL" # "BICEP CURL" or "SQUAT"
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        # Re-color image to RGB for MediaPipe
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        
        # Make detection
        results = pose.process(image)
        
        # Re-color back to BGR for OpenCV display
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Extract landmarks
        if results.pose_landmarks:
            try:
                landmarks = results.pose_landmarks.landmark
                
                if mode == "BICEP CURL":
                    # Landmarks: shoulder (11), elbow (13), wrist (15)
                    shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
                    elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
                    wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
                    hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
                    
                    # Calculate angles
                    elbow_angle = calculate_angle(shoulder, elbow, wrist)
                    shoulder_angle = calculate_angle(hip, shoulder, elbow) # Check if arm is swinging too much
                    
                    # CURL COUNTER LOGIC
                    if elbow_angle > 160:
                        stage = "down"
                    if elbow_angle < 30 and stage == "down":
                        stage = "up"
                        counter += 1
                        
                    # FORM FEEDBACK
                    if shoulder_angle > 30:
                        feedback = "Fix Form: Keep Elbow Close"
                        feedback_color = (0, 0, 255) # RED
                    elif elbow_angle < 30:
                        feedback = "Great Range!"
                        feedback_color = (0, 255, 0)
                    else:
                        feedback = "Good Form"
                        feedback_color = (0, 255, 0)

                elif mode == "SQUAT":
                    # Landmarks: hip (23), knee (25), ankle (27)
                    hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
                    knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
                    ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
                    shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]

                    # Calculate angles
                    knee_angle = calculate_angle(hip, knee, ankle)
                    back_angle = calculate_angle(shoulder, hip, knee) # check if leaning too far forward

                    # SQUAT COUNTER LOGIC
                    if knee_angle > 160:
                        stage = "up"
                    if knee_angle < 90 and stage == "up":
                        stage = "down"
                        counter += 1
                    
                    # FORM FEEDBACK
                    if back_angle < 150: # Leaning too far forward
                        feedback = "Fix form: Keep Back Straight"
                        feedback_color = (0, 0, 255)
                    elif knee_angle < 90:
                        feedback = "Deep Squat: Excellent!"
                        feedback_color = (0, 255, 0)
                    else:
                        feedback = "Good depth"
                        feedback_color = (0, 255, 0)

            except Exception as e:
                # Log error only once or on major changes
                pass
        else:
            feedback = "No Person Detected"
            feedback_color = (100, 100, 100) # Gray
            stage = None
            
        # UI OVERLAY (Modern Styled HUD)
        h, w, _ = image.shape
        
        # Status Box
        cv2.rectangle(image, (0,0), (w, 100), (45, 45, 45), -1)
        
        # Display Repo/Exercise Info
        cv2.putText(image, f"MODE: {mode}", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(image, "Press 'M' to Switch | 'Q' to Quit", (20, 75), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1, cv2.LINE_AA)
        
        # Rep count display
        cv2.putText(image, 'REPS', (w//3, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1, cv2.LINE_AA)
        cv2.putText(image, f"{counter:02d}", 
                    (w//3 - 5, 85), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3, cv2.LINE_AA)
            
        # Stage display
        cv2.putText(image, 'STAGE', (w//2, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1, cv2.LINE_AA)
        cv2.putText(image, str(stage).upper() if stage else "---", 
                    (w//2 - 10, 85), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
            
        # Feedback display
        cv2.putText(image, 'INSTRUCTOR FEEDBACK', (2*w//3, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1, cv2.LINE_AA)
        cv2.putText(image, feedback, 
                    (2*w//3 - 10, 85), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, feedback_color, 2, cv2.LINE_AA)

        # Render pose landmarks
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                                     mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2), 
                                     mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
                                     )
        
        cv2.imshow('AI Virtual Gym Instructor', image)
        
        key = cv2.waitKey(10) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('m'):
            # Reset counters and switch mode
            mode = "SQUAT" if mode == "BICEP CURL" else "BICEP CURL"
            counter = 0
            stage = None
            feedback = "New Mode Started"
            feedback_color = (255, 255, 255)
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
