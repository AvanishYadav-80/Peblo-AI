import os
from gtts import gTTS
import uuid

def text_to_speech(text: str, output_dir: str = "uploads") -> str:
    """
    Converts text to speech and saves it as an mp3 file.
    Returns the path to the saved file.
    """
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        filename = f"{uuid.uuid4()}.mp3"
        file_path = os.path.join(output_dir, filename)
        
        tts = gTTS(text=text, lang='en')
        tts.save(file_path)
        
        return file_path
    except Exception as e:
        print(f"TTS Error: {e}")
        return None
