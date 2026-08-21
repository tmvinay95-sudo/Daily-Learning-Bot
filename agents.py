import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class BaseAgent:
    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt
        self.model = genai.GenerativeModel('gemini-pro')
    
    async def process(self, message: str, context: dict) -> str:
        full_prompt = f"{self.system_prompt}\n\nUser: {message}"
        response = self.model.generate_content(full_prompt)
        return response.text

class LessonAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="📚 Lesson Agent",
            system_prompt="You are an expert teacher. Create a clear lesson."
        )

class QuizAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="📝 Quiz Agent",
            system_prompt="You are a quiz master. Create 3 multiple-choice questions."
        )

class ExplainAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="❓ Explain Agent",
            system_prompt="You are a patient tutor. Explain concepts clearly."
        )

class GeneralAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="🤖 Assistant",
            system_prompt="You are a helpful learning assistant."
        )
