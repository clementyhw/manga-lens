# import ollama

# botModelName = 'qwen-3.5-hau' 

# def translate_text(text):
#     prompt = f"Translate the following manga text to natural English. Output ONLY the translation, nothing else: {text}"
#     response = ollama.chat(model='qwen:7b', messages=[
#         {'role': 'user', 'content': prompt}
#     ])
#     return response['message']['content']

import ollama

class TranslatorPipeline:
    def __init__(self, model_name="qwen-hau35-nothink"):
        """
        Initialize the translator. 
        Make sure the model_name matches exactly what you downloaded in Ollama!
        """
        self.model_name = model_name

    def translate(self, text):
        """
        Sends the text to the local LLM and retrieves only the English translation.
        """
        if not text or not text.strip():
            return ""

        # The system prompt enforces strict rules for the LLM
        system_prompt = (
            "You are an expert manga translator. "
            "Translate the given Japanese or Chinese text into natural, conversational English. "
            "Output STRICTLY the translated text and nothing else. "
            "Do not include explanations, romaji, or conversational filler."
        )

        try:
            # Send the request to your local Ollama server
            response = ollama.chat(model=self.model_name, messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': text}
            ])
            
            # Extract and return the cleaned-up string
            english_text = response['message']['content'].strip()
            return english_text
            
        except Exception as e:
            print(f"Ollama connection error: {e}")
            print("Make sure Ollama is running in the background!")
            return "[Translation Error]"
        

        
# --- TEMPORARY TEST CODE ---
# if __name__ == "__main__":
#     print("Connecting to Ollama...")
#     translator = TranslatorPipeline()
    
#     test_text = "お前はもう死んでいる!"
#     print(f"Original: {test_text}")
    
#     result = translator.translate(test_text)
#     print(f"Translation: {result}")