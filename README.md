# MangaLens -- Local Real-Time Manga Translator

A local desktop overlay application for translating Japanese/Chinese manga and webtoon pages in real-time. Runs entirely on your own hardware.


## Usage:
Simply drag the adjustable frame over your manga page, click "Translate". The English text will render inside the speech bubbles.

## Features

* **Local Software:** All computer vision, OCR, and translation happens locally on your machine (considering adding APIs in later versions).
* **UI Overlay:** A transparent, frameless PyQt6 window that overlays directly on top of your screen, browser, or comic reader.
* **Bubble Detection:** Uses a fine-tuned YOLOv8 model (`comic-speech-bubble-detector-yolov8m`) to accurately isolate speech bubbles and ignore complex background art.
* **Manga OCR:** Integrates `manga-ocr` (a vision-transformer) to cleanly read vertical Japanese characters.
* **Translation Engines for Different Hardware:**
  * **High-End (GPU VRAM >=8GB Recommended):** Connects to [Ollama](https://ollama.com/) to use local LLMs (like Qwen 3.5 or gpt-oss) for better contextual, natural-sounding translations.
  * **Low-End (Runs on CPU, Default):** A lightweight NMT model (MarianMT/Helsinki-NLP) that runs without heavy VRAM requirements.

## Tech Stack

* **Frontend:** PyQt6
* **Screen Capture:** mss
* **Detection:** OpenCV, Ultralytics (YOLOv8)
* **OCR:** manga-ocr (PyTorch)
* **Translation:** Ollama (Python Client), Transformers (MarianMT)

## Installation

### Prerequisites
1. Python 3.10 or higher.
2. [Ollama](https://ollama.com/) (Optional, but recommended for the better translation quality).
3. **Windows Users:** You must have the [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) installed for PyTorch to work.

### Setup
Option 1 - Clone the repository and running the application:
   ```bash
   git clone [https://github.com/yourusername/manga-lens.git](https://github.com/yourusername/manga-lens.git)
   cd manga-lens
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   pip install PyQt6 mss manga-ocr ollama opencv-python numpy Pillow torch torchvision ultralytics huggingface_hub transformers sentencepiece
   ollama run qwen:7b #or any models you have
   python main.py
   ```
Option 2 - Install as .exe (in progress)
