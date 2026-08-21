from enum import Enum

class AgentType(Enum):
    LESSON = "lesson"
    QUIZ = "quiz"
    EXPLAIN = "explain"
    GENERAL = "general"

class Router:
    async def route(self, message: str, session_id: str) -> dict:
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['quiz', 'test', 'question']):
            return {'agent': AgentType.QUIZ, 'topic': message}
        elif any(word in message_lower for word in ['explain', 'what is', 'how does']):
            return {'agent': AgentType.EXPLAIN, 'topic': message}
        elif any(word in message_lower for word in ['lesson', 'learn', 'teach']):
            return {'agent': AgentType.LESSON, 'topic': message}
        else:
            return {'agent': AgentType.GENERAL, 'topic': message}
