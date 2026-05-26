from ultralytics import YOLO


model = YOLO(r"D:\best.pt")
model.export(format="onnx")