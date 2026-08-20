from .ollama import generate

def plan(idea: str, model: str) -> str:
    prompt = f'''You are a senior software architect. Turn this project idea into a concise implementation specification. Include: goal, users, MVP features, tech stack, file structure, commands, and acceptance criteria. Prefer the simplest viable design.\n\nIDEA:\n{idea}'''
    return generate(prompt, model)
