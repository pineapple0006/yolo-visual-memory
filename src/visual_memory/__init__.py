import random
import sys
import threading

import cv2
from flask import Flask, render_template, request
from ultralytics import YOLO

PERMUTATION_OPTIONS = list("AAAABBBBCCCCDDDDEEEE")

model = YOLO("best.pt")

cam = cv2.VideoCapture(1)

current_frame = None

app = Flask(__name__)
round_number = 0
current_placement = ""
current_permutation = ""
has_shown_permutation = False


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
    global current_placement
    res = model.predict(frame)
    results: list[tuple[int, float, float]] = []
    for idx, box in enumerate(res[0].boxes.xywhn):
        results.append(
            (model.names[int(res[0].boxes.cls[idx])], float(box[0]), float(box[1]))
        )
    results.sort(key=lambda result: result[2])
    final_results = []
    for y in range(4):
        final_results += sorted(
            results[5 * y : 5 * y + 5], key=lambda result: result[1]
        )
    current_placement = "".join([result[0] for result in final_results])


def get_frame():
    return current_frame


def generate_permutation(amount):
    amount = min(amount, 20)
    options = PERMUTATION_OPTIONS.copy()
    permutation = [
        options.pop(random.randint(0, len(options) - 1)) for _ in range(amount)
    ] + ["X"] * (20 - amount)
    random.shuffle(permutation)
    return "".join(permutation)


def start_round():
    pass


@app.route("/", methods=["GET", "POST"])
def game_view():
    if request.method == "POST":
        if round_number != 0:
            start_round()
        else:
            process_picture(get_frame())
    return render_template("index.html", grid=current_permutation, )


@app.route("/restart", methods=["POST"])
def restart():
    if request.method == "POST":
        pass


def main() -> None:
    global current_permutation
    current_permutation = generate_permutation(5)
    t = threading.Thread(target=_grab_frames)
    t.daemon = True
    t.start()

    app.run(debug=False, port=5001)
