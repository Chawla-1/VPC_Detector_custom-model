from ultralytics import YOLO

def main():
    # load pre-trained small YOLOv8 model (runs on CPU)
    model = YOLO("yolov8n.pt")

    # start training
    model.train(
        data="data/data.yaml",
        epochs=50,
        imgsz=640,
        batch=4,
        device="cpu",      # Ensures no GPU is used
        workers=1,
        patience=15,
        optimizer="SGD"
    )

    model.save("trained-vpc.pt")

if __name__ == "__main__":
    main()
