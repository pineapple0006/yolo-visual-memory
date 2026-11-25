import random
import sys
import threading

import cv2
from flask import Flask, render_template, request
from ultralytics import YOLO

PERMUTATION_OPTIONS = list("ABCDE" * 4)

model = YOLO("best.pt")

cam = cv2.VideoCapture(1)

current_frame = None

app = Flask(__name__)
round_number = 0
current_placement = ""
current_permutation = "X" * 20
should_show_permutation = True
success = False
fucked_up = False
score = 0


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


def start_round(amount):
    global current_permutation, should_show_permutation
    should_show_permutation = True
    current_permutation = generate_permutation(amount)


@app.route("/", methods=["GET", "POST"])
def game_view():
    global \
        round_number, \
        should_show_permutation, \
        current_permutation, \
        success, \
        fucked_up, \
        score
    should_show_permutation = False
    status = False
    if request.method == "POST":
        score = round_number
        if int(request.args.get("reset", "0")):
            round_number = 0
            should_show_permutation = True
            current_permutation = "X" * 20
            fucked_up = False

        elif round_number == 0:
            fucked_up = False
            round_number += 1
            start_round(round_number)
            success = False

        elif not int(request.args.get("next", "0")):
            process_picture(get_frame())
            if len(current_placement) == 20:
                status = current_permutation == current_placement
                success = status
                should_show_permutation = True
                fucked_up = not success
                if fucked_up:
                    round_number = 0

        if success and int(request.args.get("next", "0")):
            round_number += 1
            start_round(round_number)
            success = False

    return render_template(
        "index.html",
        grid=(current_permutation if should_show_permutation else "X" * 20),
        round_num=round_number,
        scr=score,
        show_seconds=((0.2 * min(round_number, 20) + 5) - max(round_number - 20, 0))
        if not fucked_up
        else 9999999999,
        waiting=(1 if status else 0),
        failed=(1 if fucked_up else 0),
    )


def main() -> None:
    t = threading.Thread(target=_grab_frames)
    t.daemon = True
    t.start()

    process_picture(get_frame())

    app.run(debug=False, port=5001)
