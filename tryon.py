from flask import Flask, Response, render_template,request
import cv2
import cvzone
import os
import math
from cvzone.PoseModule import PoseDetector
from cvzone.FaceMeshModule import FaceMeshDetector


app = Flask(__name__, 
    template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), 'static')
)


@app.route("/reels")
def show_reels():
    return render_template("reels.html")  


# Resources
base_path = os.path.join(os.path.dirname(__file__), "Resources")

# Modules
pose_detector = PoseDetector()
face_detector = FaceMeshDetector(maxFaces=1)

def distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def get_video_capture():
    return cv2.VideoCapture(0)

@app.route("/")
def index():
    return render_template("reels.html")
# ---- Clothes Try-On ----
@app.route("/clothesAR")
def clothes_ar():
    item = request.args.get("item")
    if not item:
        return "Missing item name", 400

    # Resolve the correct path
    shirt_path = os.path.join(app.static_folder, 'clothes', item)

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
                    if shirt is None or shirt.shape[2] != 4:
                        print(f"Failed to load or invalid shirt: {shirt_path}")
                        continue

                    shirt = cv2.resize(shirt, (shirt_width, max(1, int(shirt_width * shirt_ratio))))
                    offset = int(44 * (shoulder_width / 190)), int(48 * (shoulder_width / 190))

                    img = cvzone.overlayPNG(img, shirt, (lm12[0] - offset[0], lm12[1] - offset[1]))
                except Exception as e:
                    print("Shirt overlay failed:", e)

            ret, buffer = cv2.imencode('.jpg', img)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


# ---- Specs Try-On ----
@app.route("/specsAR")
def specs_ar():
    item = request.args.get("item")
    if not item:
        return "Missing item name", 400

    specs_path = os.path.join(base_path, "Glasses", item)
    cap = get_video_capture()

    def generate_frames():
        try:
            while True:
                success, img = cap.read()
                if not success:
                    print("Failed to read from camera")
                    break

                img, faces = face_detector.findFaceMesh(img, draw=False)

                if faces:
                    face = faces[0]
                    try:
                        left = face[33]  
                        right = face[263] 
                        nose = face[1]    
                        width = int(distance(left, right) * 1.8)
                        height = int(width * 0.6)  
                        specs = cv2.imread(specs_path, cv2.IMREAD_UNCHANGED)
                        if specs is None or specs.shape[2] != 4:
                            print("Invalid specs image or missing alpha channel")
                            continue

                        specs = cv2.resize(specs, (width, height))
                        x = nose[0] - width // 2
                        y = nose[1] - height // 2 - 25

                        img = cvzone.overlayPNG(img, specs, (x, y))
                    except Exception as e:
                        print("Specs overlay error:", e)
                else:
                    print("No face detected")

                ret, buffer = cv2.imencode('.jpg', img)
                if not ret:
                    continue
                yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' +
                       buffer.tobytes() +
                       b'\r\n')
        finally:
            cap.release()

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# ---- Jewelry Try-On ----
@app.route("/jewelryAR")
def jewelry_ar():
    item = request.args.get("item")
    if not item:
        return "Missing item name", 400
    jewelry_path = os.path.join(base_path, "jewelry", item)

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
                    forehead = face[10]  
                    width = 80  

                    jewel = cv2.imread(jewelry_path, cv2.IMREAD_UNCHANGED)
                    if jewel is None or jewel.shape[2] != 4:
                        print("Invalid jewelry image or missing alpha channel")
                        continue

                    jewel = cv2.resize(jewel, (width, int(width * jewel.shape[0] / jewel.shape[1])))
                    img = cvzone.overlayPNG(img, jewel, (forehead[0] - width // 2, forehead[1] - 80))
                except Exception as e:
                    print("Jewelry overlay failed:", e)

            ret, buffer = cv2.imencode('.jpg', img)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(debug=True, port=5001)
