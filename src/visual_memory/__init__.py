import sys
import threading

import cv2
from flask import Flask, render_template, request
from ultralytics import YOLO

model = YOLO("yolo26n.pt")

cam = cv2.VideoCapture(1)

current_frame = None

app = Flask(__name__)
round_number = 0


def sort_results(results):
    sorted_results = []

    return sorted_results


def _grab_frames():
    global current_frame
    while True:
        ret, frame = cam.read()
        if not ret:
            print("Frame failed, retrying...")
        current_frame = frame


def process_picture(frame):
    results = model.predict(frame)
    for result in results:
        for box in result.boxes:
            print(box.xywhn)


def get_frame():
    return current_frame


def generate_permutation():
    pass


def start_round():
    pass


@app.route("/", methods=["GET", "POST"])
def game_view():
    if request.method == "POST":
        if round_number != 0:
            start_round()
        else:
            process_picture(get_frame())
    return render_template("index.html", grid=" X     O    O      XO    ")


def main() -> None:
    t = threading.Thread(target=_grab_frames)
    t.daemon = True
    t.start()

    app.run()
