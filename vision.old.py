import cv2
import numpy as np
from manga_ocr import MangaOcr

class VisionPipeline:
    def __init__(self):
        print("Loading manga-ocr model into VRAM... Please wait.")
        # This initializes the AI. It might take 5-15 seconds the first time.
        self.mocr = MangaOcr()
        print("manga-ocr loaded successfully!")

    def process_image(self, pil_image):
        results = []
        
        open_cv_image = np.array(pil_image)
        open_cv_image = open_cv_image[:, :, ::-1].copy() 

        gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            
            if 500 < area < 50000:
                x, y, w, h = cv2.boundingRect(contour)
                
                # --- NEW SMART FILTERS ---
                
                # Aspect Ratio Check:
                # bubbles are somewhat boxy or circular, if width/height ratio is unusual (like maybe a sword), skip
        
                aspect_ratio = float(w) / float(h)
                if aspect_ratio < 0.15 or aspect_ratio > 6.0:
                    continue 

                # Ink Density Check (test to check if theres text inside)
                # look at the black & white threshold of just this specific shape
                bubble_roi = thresh[y:y+h, x:x+w]
                
                total_pixels = w * h
                white_pixels = cv2.countNonZero(bubble_roi)
                black_pixels = total_pixels - white_pixels
                
                # Calculate the percentage of black pixels (ink) inside the white box
                ink_ratio = black_pixels / total_pixels
                
                # **Gemini advice change if needed**:
                # If box is 99% white, it's a blank wall/face. 
                # If over 40% black, it's likely a dark piece of clothing or art.
                # Manga text usually takes up between 2% and 30% of a bubble's space.
                
                if ink_ratio < 0.03 or ink_ratio > 0.40:
                    continue
                
                # --- END OF SMART FILTERS ---

                # If it survives the filters, crop and send to manga-ocr
                bubble_crop = pil_image.crop((x, y, x + w, y + h))
                
                try:
                    text = self.mocr(bubble_crop)
                    if text and text.strip():
                        results.append({
                            'box': (x, y, w, h),
                            'japanese_text': text
                        })
                except Exception as e:
                    print(f"Error reading a bubble: {e}")

        return results

    # def process_image(self, pil_image):
    #     """
    #     Takes a PIL Image, finds speech bubbles, reads them, 
    #     and returns a list of dictionaries with text and coordinates.
    #     """
    #     results = []
        
    #     # convert the PIL Image to an OpenCV format (Numpy Array)
    #     # PIL uses RGB, but OpenCV uses BGR, must swap the color channels
    #     open_cv_image = np.array(pil_image)
    #     open_cv_image = open_cv_image[:, :, ::-1].copy() 

    #     # convert to Grayscale
    #     gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)

    #     # thresholds to isolate white bubbles)
    #     # This turns everything darker than 200 to pure black, and everything lighter to pure white.
    #     _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

    #     # Find Contours (draw invisible lines around the white shapes)
    #     contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        

    #     # Loop through the detected shapes
    #     for contour in contours:
    #         # Get the area of the shape
    #         area = cv2.contourArea(contour)
            
    #         # Filter out shapes that are too small (dust/screentones) or too large (the whole page)
    #         if 500 < area < 50000:
    #             # Get the bounding box coordinates of the bubble
    #             x, y, w, h = cv2.boundingRect(contour)
                
    #             # 1. Crop the original PIL image using these coordinates
    #             # PIL crop uses (left, upper, right, lower)
    #             bubble_crop = pil_image.crop((x, y, x + w, y + h))
                
    #             # 2. Pass the cropped bubble to manga-ocr
    #             try:
    #                 text = self.mocr(bubble_crop)
                    
    #                 # Only save it if it actually found text
    #                 if text and text.strip():
    #                     results.append({
    #                         'box': (x, y, w, h),
    #                         'japanese_text': text
    #                     })
    #             except Exception as e:
    #                 print(f"Error reading a bubble: {e}")

    #     return results
    
    # --- TEMPORARY TEST CODE ---
# if __name__ == "__main__":
#     from PIL import Image
#     # creating a dummy white image just to test if the model loads
#     dummy_img = Image.new('RGB', (200, 200), color = 'white')
    
#     pipeline = VisionPipeline()
#     print("Testing process...")
#     pipeline.process_image(dummy_img)
#     print("Test complete! YAYYY.")