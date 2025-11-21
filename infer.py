import json
from ultralytics import YOLO
import cv2

# All allowed component types
ALLOWED = [
    "vpc",
    "public-subnet",
    "private-subnet",
    "public-route-table",
    "private-route-table",
    "nat-gateway",
    "ec2",
    "alb",
    "rds",
    "s3",
    "sg-public",
    "sg-backend",
    "sg-db",
    "nacl-public",
    "nacl-backend-subnet",
    "nacl-db-subnet"
]

# variable templates
def default_vars(comp):
    return {
        "vpc": {"cidr_block": "10.0.0.0/16"},
        "public-subnet": {"cidr_block": "", "availability_zone": "us-east-1a"},
        "private-subnet": {"cidr_block": "", "availability_zone": "us-east-1a"},
        "public-route-table": {},
        "private-route-table": {},
        "nat-gateway": {"allocation_id": ""},
        "ec2": {"instance_type": "t2.micro", "ami": "", "subnet_type": ""},
        "alb": {"internal": False, "listener_port": 80},
        "rds": {"engine": "postgres", "instance_class": "db.t3.micro", "allocated_storage": 20},
        "s3": {"bucket_name": ""},
        "sg-public": {"allowed_ports": [80, 443]},
        "sg-backend": {"allowed_ports": [8080, 3000]},
        "sg-db": {"allowed_ports": [5432, 3306]},
        "nacl-public": {"inbound_rules": [], "outbound_rules": []},
        "nacl-backend-subnet": {"inbound_rules": [], "outbound_rules": []},
        "nacl-db-subnet": {"inbound_rules": [], "outbound_rules": []}
    }[comp]


def detect_and_format(image_path):
    model = YOLO("trained-vpc.pt")
    results = model(image_path)

    output_components = []
    bbox_dict = {}

    for box in results[0].boxes:
        cls = int(box.cls[0])
        name = results[0].names[cls]

        if name not in ALLOWED:
            continue

        x1, y1, x2, y2 = map(float, box.xyxy[0])
        bbox_dict[name] = {"bbox": (x1, y1, x2, y2)}

        output_components.append({
            "type": name,
            "variables": default_vars(name)
        })

    # -------- INFER CONNECTIONS (basic rule) --------
    connections = []
    detected = list(bbox_dict.keys())

    def exists(a, b):
        return a in detected and b in detected

    if exists("alb", "ec2"):
        connections.append({"from": "alb", "to": "ec2"})
    if exists("ec2", "rds"):
        connections.append({"from": "ec2", "to": "rds"})
    if exists("ec2", "s3"):
        connections.append({"from": "ec2", "to": "s3"})

    # format final JSON
    output = {
        "components": output_components,
        "connections": connections
    }

    return json.dumps(output, indent=2)


if __name__ == "__main__":
    img = input("Enter VPC diagram path: ")
    result_json = detect_and_format(img)
    print(result_json)
