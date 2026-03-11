import sys
import time
import torch
from PyQt6.QtWidgets import QApplication
from ui import OverlayWindow, SettingsDialog
from capture import capture_screen_area
from vision import VisionPipeline
from translator import TranslatorPipeline

def main():
    app = QApplication(sys.argv)
    window = OverlayWindow()
    
    print("Initializing Application...")
    vision = VisionPipeline()
    # initialize translator to not hardcode the model name
    translator = TranslatorPipeline() 
    print("Ready to translate!")
    
    # --- SETTINGS LOGIC ---
    def open_settings():
        # Open popup and pass the current settings to it
        dialog = SettingsDialog(translator.mode, translator.ollama_model, window)
        
        # user clicks "Save Settings" (triggers dialog.accept())
        if dialog.exec(): 
            new_mode = "ollama" if dialog.radio_ollama.isChecked() else "simple"
            new_model = dialog.model_input.text()
            
            # Update the translator handler
            translator.update_settings(new_mode, new_model)
            print(f"Settings updated: Mode={new_mode}, Model={new_model}")

    # Connect the new button
    window.settings_btn.clicked.connect(open_settings)
    # --------------------------
    
    def on_translate_clicked():
        print("Starting translation process...")
        window.set_translations([])
        window.hide()
        QApplication.processEvents() 
        time.sleep(0.15) 
        
        x = window.x()
        y = window.y()
        width = window.width()
        height = window.height()
        img = capture_screen_area(x, y, width, height)
        
        detected_data = vision.process_image(img)
        final_translations = []
        
        for item in detected_data:
            jap_text = item['japanese_text']
            box = item['box']
            
            print(f"Translating: {jap_text}")
            eng_text = translator.translate(jap_text)
            print(f"Result: {eng_text}")
            
            final_translations.append({
                'box': box,
                'english_text': eng_text
            })
            
        window.set_translations(final_translations)
        window.show()
        print("Translation complete!")
        
    window.translate_btn.clicked.connect(on_translate_clicked)
    
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()