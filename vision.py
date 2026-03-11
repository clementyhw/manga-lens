from ultralytics import YOLO
from manga_ocr import MangaOcr
from huggingface_hub import hf_hub_download

class VisionPipeline:
    def __init__(self):
        print("Downloading/Loading YOLO Bubble Detector...")
        # auto fetch the YOLO manga model from HF
        model_path = hf_hub_download(
            repo_id="ogkalu/comic-speech-bubble-detector-yolov8m", 
            filename="comic-speech-bubble-detector.pt"
        )
        
        # Initialize YOLO model
        self.yolo = YOLO(model_path)
        
        print("Loading manga-ocr into VRAM...")
        self.mocr = MangaOcr()
        print("All vision models loaded successfully!")

    def process_image(self, pil_image):
        """
        Takes a PIL Image, uses YOLO to find bubbles, 
        and uses manga-ocr to read the text inside them.
        """
        results = []
        
        # pass image to YOLO
        # conf=0.3 means will ignore objects unless it is >30% sure it's a bubble
        yolo_results = self.yolo(pil_image, conf=0.3, verbose=False)
        
        # extract the bounding boxes from the yolo result
        boxes = yolo_results[0].boxes
        
        # looping through the detected speech bubbles
        for box in boxes:
            # yolo returns coordinates as [  X_Left  ,  Y_Top  ,  X_Right  ,  Y_Bottom  ]
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            
            # Calculate width and height for UI Drawer
            w = x2 - x1
            h = y2 - y1
            
            # ignore too small boxes (prob noise or stray marks)
            if w < 20 or h < 20:
                continue
                
            # crop original image using yolo coordinates
            bubble_crop = pil_image.crop((x1, y1, x2, y2))
            
            # pass the cropped bubble to manga-ocr
            try:
                text = self.mocr(bubble_crop)
                
                # Only save if it finds Japanese characters inside
                if text and text.strip():
                    results.append({
                        'box': (x1, y1, w, h),
                        'japanese_text': text
                    })
            except Exception as e:
                print(f"Error reading a bubble: {e}")

        return results