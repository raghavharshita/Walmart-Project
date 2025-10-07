from flask import Blueprint, Response, request
import cv2
import cvzone
import os
import math
from cvzone.PoseModule import PoseDetector
from cvzone.FaceMeshModule import FaceMeshDetector

tryon_bp = Blueprint('tryon_bp', __name__)
pose_detector = PoseDetector()
face_detector = FaceMeshDetector(maxFaces=1)

# ✅ Static folder containing all assets
STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')

def distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def get_video_capture():
    return cv2.VideoCapture(0)

@tryon_bp.route("/clothesAR")
def clothes_ar():
    item = request.args.get("item")
    shirt_path = os.path.join(STATIC_DIR, 'clothes', item)
    if not os.path.exists(shirt_path):
        return f"Shirt not found: {shirt_path}", 404

    cap = get_video_capture()

    def generate_frames():
        while True:
            success, img = cap.read()
            if not success:
                break

            img = pose_detector.findPose(img)
            lmList, _ = pose_detector.findPosition(img, draw=False)

            if lmList:
                try:
                    lm11, lm12, lm23 = lmList[11][0:2], lmList[12][0:2], lmList[23][0:2]
                    shoulder_width = distance(lm11, lm12)
                    torso_height = distance(lm11, lm23)
                    shirt_ratio = torso_height / shoulder_width
                    shirt_width = max(1, int(shoulder_width * 1.2))

                    shirt = cv2.imread(shirt_path, cv2.IMREAD_UNCHANGED)
                    shirt = cv2.resize(shirt, (shirt_width, max(1, int(shirt_width * shirt_ratio))))
                    offset = int(44 * (shoulder_width / 190)), int(48 * (shoulder_width / 190))

                    img = cvzone.overlayPNG(img, shirt, (lm12[0] - offset[0], lm12[1] - offset[1]))
                except Exception as e:
                    print("Shirt overlay error:", e)

            _, buffer = cv2.imencode('.jpg', img)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@tryon_bp.route("/specsAR")
def specs_ar():
    item = request.args.get("item")
    specs_path = os.path.join(STATIC_DIR, "Glasses", item)
    print("Attempting to load specs from:", specs_path)

    cap = get_video_capture()

    def generate_frames():
        while True:
            success, img = cap.read()
            if not success:
                break
            img, faces = face_detector.findFaceMesh(img, draw=False)
            if faces:
                try:
                    face = faces[0]
                    left, right, nose = face[33], face[263], face[1]
                    width = int(distance(left, right) * 1.8)
                    height = int(width * 0.6)
                    specs = cv2.imread(specs_path, cv2.IMREAD_UNCHANGED)
                    if specs is None:
                        print("❌ Failed to load specs image!")
                    else:
                        print("✅ Specs image loaded. Shape:", specs.shape)
                    specs = cv2.resize(specs, (width, height))
                    x, y = nose[0] - width // 2, nose[1] - height // 2 - 25
                    img = cvzone.overlayPNG(img, specs, (x, y))
                except Exception as e:
                    print("Specs overlay error:", e)

            _, buffer = cv2.imencode('.jpg', img)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@tryon_bp.route("/jewelryAR")
def jewelry_ar():
    item = request.args.get("item")
    jewelry_path = os.path.join(STATIC_DIR, "jewelry", item)
    cap = get_video_capture()

    def generate_frames():
        while True:
            success, img = cap.read()
            if not success:
                break
            img, faces = face_detector.findFaceMesh(img, draw=False)
            if faces:
                try:
                    forehead = faces[0][10]
                    width = 80
                    jewel = cv2.imread(jewelry_path, cv2.IMREAD_UNCHANGED)
                    jewel = cv2.resize(jewel, (width, int(width * jewel.shape[0] / jewel.shape[1])))
                    img = cvzone.overlayPNG(img, jewel, (forehead[0] - width // 2, forehead[1] - 80))
                except Exception as e:
                    print("Jewelry overlay error:", e)

            _, buffer = cv2.imencode('.jpg', img)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
