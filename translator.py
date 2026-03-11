import ollama

class TranslatorPipeline:
    def __init__(self):
        self.mode = "ollama" # Default mode
        self.ollama_model = "qwen:7b" # Default model
        
        # We will hold the lightweight model here if the user requests it
        self.simple_model = None
        self.simple_tokenizer = None

    def update_settings(self, mode, ollama_model_name):
        """Called by the UI when the user clicks 'Save' in Settings."""
        self.mode = mode
        self.ollama_model = ollama_model_name
        
        # If they switched to simple mode, load the MarianMT model
        if self.mode == "simple" and self.simple_model is None:
            print("Loading lightweight CPU translation model (this takes a moment the first time)...")
            from transformers import MarianMTModel, MarianTokenizer
            
            model_name = "Helsinki-NLP/opus-mt-ja-en"
            self.simple_tokenizer = MarianTokenizer.from_pretrained(model_name)
            self.simple_model = MarianMTModel.from_pretrained(model_name)
            print("Lightweight model loaded!")

    def translate(self, text):
        if not text or not text.strip():
            return ""

        if self.mode == "ollama":
            # --- HIGH-END LLM MODE ---
            system_prompt = (
                "You are an expert manga translator. "
                "Translate the given Japanese text into natural, conversational English. "
                "Output STRICTLY the translated text and nothing else."
            )
            try:
                response = ollama.chat(model=self.ollama_model, messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': text}
                ])
                return response['message']['content'].strip()
            except Exception as e:
                print(f"Ollama Error: {e}")
                return "[Ollama Error]"
                
        elif self.mode == "simple":
            # --- LOW-END CPU MODE ---
            try:
                # Tokenize the Japanese text
                inputs = self.simple_tokenizer(text, return_tensors="pt", padding=True)
                # Generate English translation
                translated_tokens = self.simple_model.generate(**inputs)
                # Decode back into readable text
                english_text = self.simple_tokenizer.decode(translated_tokens[0], skip_special_tokens=True)
                return english_text
            except Exception as e:
                print(f"Simple Model Error: {e}")
                return "[Translation Error]"