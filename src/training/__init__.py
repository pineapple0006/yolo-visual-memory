import os

from ultralytics import YOLO


def main():
    print(os.path.dirname(os.path.realpath(__file__)))
    model = YOLO("yolo26n.pt")
    model.train(data="data.yaml", epochs=5, imgsz=640, project="runs", device="cpu")


if __name__ == "__main__":
    main()
