def build_post_prompt(persona, topic, context):
    return f"""
Persona: {persona}
Topic: {topic}
Context: {' | '.join(context)}

Write a strong, opinionated post under 280 characters.
"""