# import streamlit as st
# import cv2
# import tempfile
# import numpy as np

# from model import load_model, run_inference
# from utils import annotate_frame

# st.set_page_config(page_title="YOLO Pose - Fall & Running Detection", layout="wide")
# st.title("🚨 YOLO Pose: Fall & Running Detection")

# st.sidebar.header("Input Source")
# source = st.sidebar.radio(
#     "Choose input type",
#     ["Webcam", "Upload Image", "Upload Video", "RTSP Stream"]
# )

# run = st.sidebar.checkbox("Start Processing", value=True)
# FRAME_WINDOW = st.image([])

# # Load model once
# model = load_model()

# # ---------------- Webcam ----------------
# if source == "Webcam":
#     cap = cv2.VideoCapture(0)

#     while run:
#         ret, frame = cap.read()
#         if not ret:
#             st.warning("Unable to access webcam")
#             break

#         results = run_inference(model, frame)
#         annotated = annotate_frame(frame, results)
#         FRAME_WINDOW.image(annotated, channels="BGR")

#     cap.release()

# # ---------------- Image Upload ----------------
# elif source == "Upload Image":
#     img_file = st.file_uploader("Upload an image", type=["jpg","jpeg","png"])

#     if img_file is not None:
#         bytes_data = img_file.read()
#         np_img = np.frombuffer(bytes_data, np.uint8)
#         frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

#         results = run_inference(model, frame)
#         annotated = annotate_frame(frame, results)
#         st.image(annotated, channels="BGR")

# # ---------------- Video Upload ----------------
# elif source == "Upload Video":
#     vid_file = st.file_uploader("Upload a video", type=["mp4","avi","mov"])

#     if vid_file is not None:
#         tfile = tempfile.NamedTemporaryFile(delete=False)
#         tfile.write(vid_file.read())

#         cap = cv2.VideoCapture(tfile.name)

#         while run and cap.isOpened():
#             ret, frame = cap.read()
#             if not ret:
#                 break

#             results = run_inference(model, frame)
#             annotated = annotate_frame(frame, results)
#             FRAME_WINDOW.image(annotated, channels="BGR")

#         cap.release()

# # ---------------- RTSP Stream ----------------
# elif source == "RTSP Stream":
#     rtsp_url = st.sidebar.text_input("Enter RTSP URL")

#     if rtsp_url:
#         cap = cv2.VideoCapture(rtsp_url)

#         while run and cap.isOpened():
#             ret, frame = cap.read()
#             if not ret:
#                 st.warning("Failed to read RTSP stream")
#                 break

#             results = run_inference(model, frame)
#             annotated = annotate_frame(frame, results)
#             FRAME_WINDOW.image(annotated, channels="BGR")

#         cap.release()

# st.sidebar.markdown("---")
# st.sidebar.info("Webcam | Image | Video | RTSP")


import streamlit as st
import cv2
import tempfile
import numpy as np
import time

from model import load_model, run_inference
from utils import annotate_frame

# -----------------------------
# Streamlit Config
# -----------------------------
st.set_page_config(
    page_title="YOLO Pose - Fall & Running Detection",
    layout="wide"
)

st.title("🚨 YOLO Pose: Fall & Running Detection")

st.sidebar.header("Input Source")
source = st.sidebar.radio(
    "Choose input type",
    ["Webcam", "Upload Image", "Upload Video", "RTSP Stream"]
)

run = st.sidebar.checkbox("Start Processing", value=True)
FRAME_WINDOW = st.image([])

# Load model once (cached)
model = load_model()

frame_counter = 0  # for better running detection

# -----------------------------
# WEBCAM
# -----------------------------
if source == "Webcam":
    cap = cv2.VideoCapture(0)

    while run:
        ret, frame = cap.read()
        if not ret:
            st.warning("Unable to access webcam")
            break

        frame_counter += 1

        results = run_inference(model, frame)

        annotated = annotate_frame(
            frame,
            results,
            frame_idx=frame_counter
        )

        FRAME_WINDOW.image(annotated, channels="BGR")

        time.sleep(0.01)  # reduces Streamlit warnings

    cap.release()

# -----------------------------
# IMAGE UPLOAD
# -----------------------------
elif source == "Upload Image":
    img_file = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png"]
    )

    if img_file is not None:
        bytes_data = img_file.read()
        np_img = np.frombuffer(bytes_data, np.uint8)
        frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        results = run_inference(model, frame)

        annotated = annotate_frame(
            frame,
            results,
            frame_idx=1
        )

        st.image(annotated, channels="BGR")

# -----------------------------
# VIDEO UPLOAD
# -----------------------------
elif source == "Upload Video":
    vid_file = st.file_uploader(
        "Upload a video",
        type=["mp4", "avi", "mov"]
    )

    if vid_file is not None:
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(vid_file.read())

        cap = cv2.VideoCapture(tfile.name)

        frame_counter = 0

        while run and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_counter += 1

            results = run_inference(model, frame)

            annotated = annotate_frame(
                frame,
                results,
                frame_idx=frame_counter
            )

            FRAME_WINDOW.image(annotated, channels="BGR")

            time.sleep(0.01)

        cap.release()

# -----------------------------
# RTSP STREAM
# -----------------------------
elif source == "RTSP Stream":
    rtsp_url = st.sidebar.text_input("Enter RTSP URL")

    if rtsp_url:
        cap = cv2.VideoCapture(rtsp_url)

        frame_counter = 0

        while run and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                st.warning("Failed to read RTSP stream")
                break

            frame_counter += 1

            results = run_inference(model, frame)

            annotated = annotate_frame(
                frame,
                results,
                frame_idx=frame_counter
            )

            FRAME_WINDOW.image(annotated, channels="BGR")

            time.sleep(0.01)

        cap.release()

st.sidebar.markdown("---")
st.sidebar.info("Webcam | Image | Video | RTSP")
st.sidebar.caption("Uses: yolov8n-pose + improved fall/run logic")
