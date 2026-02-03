# # # # import cv2
# # # # import numpy as np

# # # # prev_centers = {}

# # # # def get_center(box):
# # # #     x1, y1, x2, y2 = box
# # # #     return ((x1 + x2) / 2, (y1 + y2) / 2)

# # # # def detect_fall(kpts):
# # # #     head = kpts[0]
# # # #     hip = kpts[8]
# # # #     ankle = kpts[15]

# # # #     cond1 = head[1] > hip[1]

# # # #     body_height = abs(head[1] - ankle[1])
# # # #     body_width = abs(kpts[5][0] - kpts[6][0])
# # # #     cond2 = body_height < body_width * 0.8

# # # #     return cond1 and cond2

# # # # def detect_running(person_id, current_center, threshold=15):
# # # #     global prev_centers

# # # #     if person_id not in prev_centers:
# # # #         prev_centers[person_id] = current_center
# # # #         return False, 0.0

# # # #     prev = prev_centers[person_id]
# # # #     speed = np.sqrt(
# # # #         (current_center[0] - prev[0])**2 +
# # # #         (current_center[1] - prev[1])**2
# # # #     )

# # # #     prev_centers[person_id] = current_center
# # # #     return speed > threshold, speed

# # # # def annotate_frame(frame, results):
# # # #     annotated = frame.copy()

# # # #     if results is None or len(results) == 0:
# # # #         return annotated

# # # #     r = results[0]

# # # #     if r.boxes is None or r.keypoints is None:
# # # #         return annotated

# # # #     boxes = r.boxes.xyxy.cpu().numpy()
# # # #     kpts = r.keypoints.xy.cpu().numpy()

# # # #     for i, box in enumerate(boxes):
# # # #         x1, y1, x2, y2 = map(int, box)
# # # #         center = get_center(box)

# # # #         is_fall = detect_fall(kpts[i])
# # # #         is_running, speed = detect_running(i, center)

# # # #         if is_fall:
# # # #             label = "FALL DETECTED"
# # # #             color = (0, 0, 255)
# # # #         elif is_running:
# # # #             label = f"RUNNING ({int(speed)})"
# # # #             color = (0, 165, 255)
# # # #         else:
# # # #             label = "STANDING"
# # # #             color = (0, 255, 0)

# # # #         cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

# # # #         for (x, y) in kpts[i]:
# # # #             cv2.circle(annotated, (int(x), int(y)), 3, (255, 0, 0), -1)

# # # #         cv2.putText(
# # # #             annotated,
# # # #             label,
# # # #             (x1, max(20, y1 - 10)),
# # # #             cv2.FONT_HERSHEY_SIMPLEX,
# # # #             0.6,
# # # #             color,
# # # #             2
# # # #         )

# # # #     return annotated




# # # import cv2
# # # import numpy as np

# # # prev_centers = {}
# # # prev_frames = {}

# # # def get_center(box):
# # #     x1, y1, x2, y2 = box
# # #     return ((x1 + x2) / 2, (y1 + y2) / 2)

# # # # -----------------------------
# # # # BETTER FALL DETECTION
# # # # -----------------------------
# # # def detect_fall(kpts, box):
# # #     """
# # #     More reliable fall detection based on:
# # #     - body aspect ratio
# # #     - torso angle
# # #     - vertical body height
# # #     """

# # #     head = kpts[0]
# # #     hip = kpts[8]
# # #     ankle = kpts[15]
# # #     shoulder_l = kpts[5]
# # #     shoulder_r = kpts[6]

# # #     # ---- 1) BODY ASPECT RATIO ----
# # #     x1, y1, x2, y2 = box
# # #     box_w = abs(x2 - x1)
# # #     box_h = abs(y2 - y1)

# # #     # If width >> height, person is likely lying down
# # #     ratio = box_w / max(1, box_h)

# # #     lying_condition = ratio > 1.4

# # #     # ---- 2) TORSO ANGLE ----
# # #     # Angle between head and hip
# # #     dx = hip[0] - head[0]
# # #     dy = hip[1] - head[1]
# # #     angle = abs(np.degrees(np.arctan2(dy, dx)))

# # #     horizontal_body = (angle < 30 or angle > 150)

# # #     # ---- 3) BODY HEIGHT ----
# # #     body_height = abs(head[1] - ankle[1])
# # #     shoulder_width = abs(shoulder_l[0] - shoulder_r[0])

# # #     short_body = body_height < shoulder_width * 1.2

# # #     # Final fall decision
# # #     is_fall = (lying_condition and horizontal_body) or short_body

# # #     return is_fall

# # # # -----------------------------
# # # # BETTER RUNNING DETECTION
# # # # -----------------------------
# # # def detect_running(person_id, current_center, frame_idx, threshold=18):
# # #     global prev_centers, prev_frames

# # #     if person_id not in prev_centers:
# # #         prev_centers[person_id] = current_center
# # #         prev_frames[person_id] = frame_idx
# # #         return False, 0.0

# # #     prev = prev_centers[person_id]
# # #     prev_f = prev_frames[person_id]

# # #     # pixels moved per frame
# # #     dist = np.sqrt(
# # #         (current_center[0] - prev[0])**2 +
# # #         (current_center[1] - prev[1])**2
# # #     )

# # #     frames_diff = max(1, frame_idx - prev_f)
# # #     speed = dist / frames_diff

# # #     prev_centers[person_id] = current_center
# # #     prev_frames[person_id] = frame_idx

# # #     return speed > threshold, speed

# # # # -----------------------------
# # # # ANNOTATION (UPDATED)
# # # # -----------------------------
# # # def annotate_frame(frame, results, frame_idx=0):
# # #     annotated = frame.copy()

# # #     if results is None or len(results) == 0:
# # #         return annotated

# # #     r = results[0]

# # #     if r.boxes is None or r.keypoints is None:
# # #         return annotated

# # #     boxes = r.boxes.xyxy.cpu().numpy()
# # #     kpts = r.keypoints.xy.cpu().numpy()

# # #     for i, box in enumerate(boxes):
# # #         x1, y1, x2, y2 = map(int, box)
# # #         center = get_center(box)

# # #         is_fall = detect_fall(kpts[i], box)
# # #         is_running, speed = detect_running(i, center, frame_idx)

# # #         if is_fall:
# # #             label = "FALL DETECTED"
# # #             color = (0, 0, 255)   # RED
# # #         elif is_running:
# # #             label = f"RUNNING ({int(speed)})"
# # #             color = (0, 165, 255) # ORANGE
# # #         else:
# # #             label = "STANDING"
# # #             color = (0, 255, 0)   # GREEN

# # #         # Draw bounding box
# # #         cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

# # #         # Draw keypoints
# # #         for (x, y) in kpts[i]:
# # #             cv2.circle(annotated, (int(x), int(y)), 3, (255, 0, 0), -1)

# # #         # Label
# # #         cv2.putText(
# # #             annotated,
# # #             label,
# # #             (x1, max(20, y1 - 10)),
# # #             cv2.FONT_HERSHEY_SIMPLEX,
# # #             0.6,
# # #             color,
# # #             2
# # #         )

# # #     return annotated



# # import cv2
# # import numpy as np

# # # MEMORY FOR STABILITY
# # prev_centers = {}
# # prev_frames = {}
# # fall_buffer = {}        # remembers recent fall predictions
# # LABEL_WINDOW = 5        # how many frames to smooth over
# # RUN_THRESHOLD = 22      # higher = harder to trigger "RUNNING"

# # def get_center(box):
# #     x1, y1, x2, y2 = box
# #     return ((x1 + x2) / 2, (y1 + y2) / 2)

# # # FALL DETECTION (same but used in buffer)
# # def raw_fall_check(kpts, box):
# #     head = kpts[0]
# #     hip = kpts[8]
# #     ankle = kpts[15]
# #     shoulder_l = kpts[5]
# #     shoulder_r = kpts[6]

# #     x1, y1, x2, y2 = box
# #     box_w = abs(x2 - x1)
# #     box_h = abs(y2 - y1)
# #     ratio = box_w / max(1, box_h)

# #     dx = hip[0] - head[0]
# #     dy = hip[1] - head[1]
# #     angle = abs(np.degrees(np.arctan2(dy, dx)))

# #     body_height = abs(head[1] - ankle[1])
# #     shoulder_width = abs(shoulder_l[0] - shoulder_r[0])

# #     lying_condition = ratio > 1.4
# #     horizontal_body = (angle < 30 or angle > 150)
# #     short_body = body_height < shoulder_width * 1.2

# #     return (lying_condition and horizontal_body) or short_body

# # def stabilized_fall(person_id, is_fall_now):
# #     global fall_buffer

# #     if person_id not in fall_buffer:
# #         fall_buffer[person_id] = []

# #     fall_buffer[person_id].append(is_fall_now)

# #     # keep only last N frames
# #     if len(fall_buffer[person_id]) > LABEL_WINDOW:
# #         fall_buffer[person_id].pop(0)

# #     # if majority of last frames say FALL → confirm fall
# #     return sum(fall_buffer[person_id]) >= (LABEL_WINDOW // 2 + 1)

# # # BETTER RUNNING DETECTION
# # def detect_running(person_id, current_center, frame_idx):
# #     global prev_centers, prev_frames

# #     if person_id not in prev_centers:
# #         prev_centers[person_id] = current_center
# #         prev_frames[person_id] = frame_idx
# #         return False, 0.0

# #     prev = prev_centers[person_id]
# #     prev_f = prev_frames[person_id]

# #     dist = np.sqrt(
# #         (current_center[0] - prev[0])**2 +
# #         (current_center[1] - prev[1])**2
# #     )

# #     frames_diff = max(1, frame_idx - prev_f)
# #     speed = dist / frames_diff   # pixels per frame

# #     prev_centers[person_id] = current_center
# #     prev_frames[person_id] = frame_idx

# #     # MUCH stricter threshold → walking won't trigger running
# #     return speed > RUN_THRESHOLD, speed

# # # FINAL ANNOTATION (STABLE)
# # def annotate_frame(frame, results, frame_idx=0):
# #     annotated = frame.copy()

# #     if results is None or len(results) == 0:
# #         return annotated

# #     r = results[0]

# #     if r.boxes is None or r.keypoints is None:
# #         return annotated

# #     boxes = r.boxes.xyxy.cpu().numpy()
# #     kpts = r.keypoints.xy.cpu().numpy()

# #     for i, box in enumerate(boxes):
# #         x1, y1, x2, y2 = map(int, box)
# #         center = get_center(box)

# #         # ----- FALL (with smoothing) -----
# #         raw_fall = raw_fall_check(kpts[i], box)
# #         is_fall = stabilized_fall(i, raw_fall)

# #         # ----- RUNNING (stricter) -----
# #         is_running, speed = detect_running(i, center, frame_idx)

# #         if is_fall:
# #             label = "FALL DETECTED"
# #             color = (0, 0, 255)   # RED

# #         elif is_running:
# #             label = f"RUNNING ({int(speed)})"
# #             color = (0, 165, 255) # ORANGE

# #         else:
# #             label = "STANDING"
# #             color = (0, 255, 0)   # GREEN

# #         # Draw bounding box
# #         cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

# #         # Draw keypoints
# #         for (x, y) in kpts[i]:
# #             cv2.circle(annotated, (int(x), int(y)), 3, (255, 0, 0), -1)

# #         # Label
# #         cv2.putText(
# #             annotated,
# #             label,
# #             (x1, max(20, y1 - 10)),
# #             cv2.FONT_HERSHEY_SIMPLEX,
# #             0.6,
# #             color,
# #             2
# #         )

# #     return annotated





# import cv2
# import numpy as np

# # -----------------------------
# # SIMPLE CENTROID TRACKER
# # -----------------------------
# tracks = {}          # {track_id: (x,y)}
# track_life = {}      # how long we've seen each track
# NEXT_ID = 0
# MAX_DIST = 80        # max pixel distance to match same person

# # Stability buffers (per-track, not per-detection index)
# fall_buffer = {}     
# prev_centers = {}
# prev_frames = {}

# LABEL_WINDOW = 5     # frames for fall smoothing
# RUN_THRESHOLD = 22   # pixels/frame

# def get_center(box):
#     x1, y1, x2, y2 = box
#     return ((x1 + x2) / 2, (y1 + y2) / 2)

# # ----------- TRACKING: assign stable person IDs -----------
# def assign_track_ids(boxes):
#     global NEXT_ID, tracks, track_life

#     centers = [get_center(b) for b in boxes]
#     assigned_ids = [-1] * len(centers)

#     # increase life of existing tracks
#     for tid in track_life:
#         track_life[tid] += 1

#     # try to match new centers to old tracks
#     for i, c in enumerate(centers):
#         best_tid = None
#         best_dist = MAX_DIST

#         for tid, old_c in tracks.items():
#             d = np.linalg.norm(np.array(c) - np.array(old_c))
#             if d < best_dist:
#                 best_dist = d
#                 best_tid = tid

#         if best_tid is not None:
#             assigned_ids[i] = best_tid
#             tracks[best_tid] = c
#             track_life[best_tid] = 0
#         else:
#             # create new track
#             assigned_ids[i] = NEXT_ID
#             tracks[NEXT_ID] = c
#             track_life[NEXT_ID] = 0
#             NEXT_ID += 1

#     # delete very old tracks
#     to_delete = [tid for tid, age in track_life.items() if age > 50]
#     for tid in to_delete:
#         tracks.pop(tid, None)
#         track_life.pop(tid, None)
#         fall_buffer.pop(tid, None)
#         prev_centers.pop(tid, None)
#         prev_frames.pop(tid, None)

#     return assigned_ids, centers

# # -----------------------------
# # FALL LOGIC (same idea as yours, but per TRACK)
# # -----------------------------
# def raw_fall_check(kpts, box):
#     head = kpts[0]
#     hip = kpts[8]
#     ankle = kpts[15]
#     sh_l = kpts[5]
#     sh_r = kpts[6]

#     x1, y1, x2, y2 = box
#     box_w = abs(x2 - x1)
#     box_h = abs(y2 - y1)
#     ratio = box_w / max(1, box_h)

#     dx = hip[0] - head[0]
#     dy = hip[1] - head[1]
#     angle = abs(np.degrees(np.arctan2(dy, dx)))

#     body_height = abs(head[1] - ankle[1])
#     shoulder_width = abs(sh_l[0] - sh_r[0])

#     lying_condition = ratio > 1.4
#     horizontal_body = (angle < 30 or angle > 150)
#     short_body = body_height < shoulder_width * 1.2

#     return (lying_condition and horizontal_body) or short_body

# def stabilized_fall(track_id, is_fall_now):
#     if track_id not in fall_buffer:
#         fall_buffer[track_id] = []

#     fall_buffer[track_id].append(is_fall_now)

#     if len(fall_buffer[track_id]) > LABEL_WINDOW:
#         fall_buffer[track_id].pop(0)

#     # majority vote over last N frames
#     return sum(fall_buffer[track_id]) >= (LABEL_WINDOW // 2 + 1)

# # -----------------------------
# # RUNNING (per TRACK, not per box index)
# # -----------------------------
# def detect_running(track_id, center, frame_idx):
#     if track_id not in prev_centers:
#         prev_centers[track_id] = center
#         prev_frames[track_id] = frame_idx
#         return False, 0.0

#     prev = prev_centers[track_id]
#     prev_f = prev_frames[track_id]

#     dist = np.linalg.norm(np.array(center) - np.array(prev))
#     frames_diff = max(1, frame_idx - prev_f)
#     speed = dist / frames_diff

#     prev_centers[track_id] = center
#     prev_frames[track_id] = frame_idx

#     return speed > RUN_THRESHOLD, speed

# # -----------------------------
# # FINAL ANNOTATION (TRACKED)
# # -----------------------------
# def annotate_frame(frame, results, frame_idx=0):
#     annotated = frame.copy()

#     if results is None or len(results) == 0:
#         return annotated

#     r = results[0]
#     if r.boxes is None or r.keypoints is None:
#         return annotated

#     boxes = r.boxes.xyxy.cpu().numpy()
#     kpts = r.keypoints.xy.cpu().numpy()

#     # ---- assign stable IDs ----
#     track_ids, centers = assign_track_ids(boxes)

#     for i, box in enumerate(boxes):
#         x1, y1, x2, y2 = map(int, box)
#         track_id = track_ids[i]
#         center = centers[i]

#         raw_fall = raw_fall_check(kpts[i], box)
#         is_fall = stabilized_fall(track_id, raw_fall)

#         is_running, speed = detect_running(track_id, center, frame_idx)

#         if is_fall:
#             label = f"ID {track_id}: FALL"
#             color = (0, 0, 255)
#         elif is_running:
#             label = f"ID {track_id}: RUN ({int(speed)})"
#             color = (0, 165, 255)
#         else:
#             label = f"ID {track_id}: STAND"
#             color = (0, 255, 0)

#         # draw box
#         cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

#         # draw keypoints
#         for (x, y) in kpts[i]:
#             cv2.circle(annotated, (int(x), int(y)), 3, (255, 0, 0), -1)

#         # draw label with ID
#         cv2.putText(
#             annotated,
#             label,
#             (x1, max(20, y1 - 10)),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.6,
#             color,
#             2,
#         )

#     return annotated




import cv2
import numpy as np

# -----------------------------
# TRACKING MEMORY
# -----------------------------
tracks = {}
track_life = {}
NEXT_ID = 0
MAX_DIST = 80

fall_buffer = {}
prev_centers = {}
prev_frames = {}

LABEL_WINDOW = 6      # slightly longer window → more stable
RUN_THRESHOLD = 22

def get_center(box):
    x1, y1, x2, y2 = box
    return ((x1 + x2) / 2, (y1 + y2) / 2)

# ----------- TRACKING -----------
def assign_track_ids(boxes):
    global NEXT_ID, tracks, track_life

    centers = [get_center(b) for b in boxes]
    assigned_ids = [-1] * len(centers)

    for tid in track_life:
        track_life[tid] += 1

    for i, c in enumerate(centers):
        best_tid = None
        best_dist = MAX_DIST

        for tid, old_c in tracks.items():
            d = np.linalg.norm(np.array(c) - np.array(old_c))
            if d < best_dist:
                best_dist = d
                best_tid = tid

        if best_tid is not None:
            assigned_ids[i] = best_tid
            tracks[best_tid] = c
            track_life[best_tid] = 0
        else:
            assigned_ids[i] = NEXT_ID
            tracks[NEXT_ID] = c
            track_life[NEXT_ID] = 0
            NEXT_ID += 1

    to_delete = [tid for tid, age in track_life.items() if age > 50]
    for tid in to_delete:
        tracks.pop(tid, None)
        track_life.pop(tid, None)
        fall_buffer.pop(tid, None)
        prev_centers.pop(tid, None)
        prev_frames.pop(tid, None)

    return assigned_ids, centers

# ======================================================
# 🔴  FALL LOGIC
# ======================================================
def raw_fall_check(kpts, box):
    head = kpts[0]
    hip = kpts[8]
    ankle = kpts[15]
    shoulder_l = kpts[5]
    shoulder_r = kpts[6]
    knee_l = kpts[13]
    knee_r = kpts[14]

    x1, y1, x2, y2 = box
    box_w = abs(x2 - x1)
    box_h = abs(y2 - y1)
    ratio = box_w / max(1, box_h)

    # --- 1) Horizontal body OR curled body ---
    dx = hip[0] - head[0]
    dy = hip[1] - head[1]
    angle = abs(np.degrees(np.arctan2(dy, dx)))
    horizontal_body = (angle < 35 or angle > 145)

    # --- 2) Very low body height ---
    body_height = abs(head[1] - ankle[1])
    shoulder_width = abs(shoulder_l[0] - shoulder_r[0])
    very_low_body = body_height < shoulder_width * 1.3

    # --- 3) Knees close to head (CURLED FALL case — YOUR IMAGE) ---
    knee_center = (knee_l + knee_r) / 2
    knee_head_dist = np.linalg.norm(knee_center - head)
    curled_posture = knee_head_dist < shoulder_width * 1.2

    # --- 4) Wide box compared to height ---
    lying_like = ratio > 1.25

    # FINAL DECISION
    return (lying_like and horizontal_body) or very_low_body or curled_posture

def stabilized_fall(track_id, is_fall_now):
    if track_id not in fall_buffer:
        fall_buffer[track_id] = []

    fall_buffer[track_id].append(is_fall_now)

    if len(fall_buffer[track_id]) > LABEL_WINDOW:
        fall_buffer[track_id].pop(0)

    return sum(fall_buffer[track_id]) >= (LABEL_WINDOW // 2 + 1)

# -----------------------------
# RUNNING (unchanged)
# -----------------------------
def detect_running(track_id, center, frame_idx):
    if track_id not in prev_centers:
        prev_centers[track_id] = center
        prev_frames[track_id] = frame_idx
        return False, 0.0

    prev = prev_centers[track_id]
    prev_f = prev_frames[track_id]

    dist = np.linalg.norm(np.array(center) - np.array(prev))
    frames_diff = max(1, frame_idx - prev_f)
    speed = dist / frames_diff

    prev_centers[track_id] = center
    prev_frames[track_id] = frame_idx

    return speed > RUN_THRESHOLD, speed

# -----------------------------
# FINAL ANNOTATION
# -----------------------------
def annotate_frame(frame, results, frame_idx=0):
    annotated = frame.copy()

    if results is None or len(results) == 0:
        return annotated

    r = results[0]
    if r.boxes is None or r.keypoints is None:
        return annotated

    boxes = r.boxes.xyxy.cpu().numpy()
    kpts = r.keypoints.xy.cpu().numpy()

    track_ids, centers = assign_track_ids(boxes)

    for i, box in enumerate(boxes):
        x1, y1, x2, y2 = map(int, box)
        track_id = track_ids[i]
        center = centers[i]

        raw_fall = raw_fall_check(kpts[i], box)
        is_fall = stabilized_fall(track_id, raw_fall)
        is_running, speed = detect_running(track_id, center, frame_idx)

        if is_fall:
            label = f"ID {track_id}: FALL"
            color = (0, 0, 255)
        elif is_running:
            label = f"ID {track_id}: RUN ({int(speed)})"
            color = (0, 165, 255)
        else:
            label = f"ID {track_id}: STAND"
            color = (0, 255, 0)

        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

        for (x, y) in kpts[i]:
            cv2.circle(annotated, (int(x), int(y)), 3, (255, 0, 0), -1)

        cv2.putText(
            annotated,
            label,
            (x1, max(20, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2,
        )

    return annotated
