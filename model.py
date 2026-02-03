import streamlit as st
from ultralytics import YOLO

@st.cache_resource
def load_model():
    return YOLO("yolov8n-pose.pt")

def run_inference(model, frame, conf=0.5):
    return model(frame, conf=conf)
