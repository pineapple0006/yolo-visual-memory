from ultralytics import YOLO


def main():
    model = YOLO("yolo26n.pt")
    model = model.train(data="data.yaml", epochs=40, imgsz=640)


if __name__ == "__main__":
    main()
