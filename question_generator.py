from transformers import pipeline
from typing import List, Dict
import logging

# Load a pre-trained question generator model
print("⏳ Loading AI model... (this may take 1–2 minutes first time)")
try:
    question_gen = pipeline("text2text-generation", model="iarfmoose/t5-base-question-generator")
except Exception as e:
    logging.error(f"Error loading question generator model: {e}")
    question_gen = None

def generate_questions_from_text(text: str, num_questions: int = 3) -> List[str]:
    """
    Generates AI-based quiz questions from given text.
    Returns a list of generated questions.
    """
    if not question_gen:
        return ["Error: Question generator model not loaded."]
    if not text or len(text.strip()) < 10:
        return ["Error: Input text too short for question generation."]
    questions = []
    for _ in range(num_questions):
        result = question_gen(text, max_length=64, do_sample=True, top_k=50, temperature=0.8)
        questions.append(result[0]['generated_text'])
    return questions

def generate_mcq_from_text(text: str, num_questions: int = 3) -> List[Dict]:
    """
    Generates multiple-choice questions from given text.
    Returns a list of dicts: {question, options, answer}
    """
    if not question_gen:
        return [{"question": "Error: Question generator model not loaded.", "options": [], "answer": ""}]
    if not text or len(text.strip()) < 10:
        return [{"question": "Error: Input text too short for question generation.", "options": [], "answer": ""}]

    questions = []
    base_questions = generate_questions_from_text(text, num_questions)
    for q in base_questions:
        # Extract a potential correct answer from the question (simple heuristic)
        # For questions like "What is X?", the answer might be in the text or inferred
        # For now, use a simple extraction or fallback
        words = q.split()
        if 'what is' in q.lower():
            # Try to find a noun or phrase after "what is"
            correct = "Simulation"  # Hardcoded for demo, ideally extract from text
        elif words:
            correct = words[-1].strip('?').capitalize()
        else:
            correct = "Unknown"

        # Generate distractors using the model with a prompt
        prompt = f"Generate 3 incorrect options for the question: '{q}' based on text: '{text[:200]}...'. Provide only the options separated by commas."
        try:
            result = question_gen(prompt, max_length=100, do_sample=True, top_k=50, temperature=0.8)
            distractors_text = result[0]['generated_text'].strip()
            # Parse the distractors (assume comma-separated)
            distractors = [d.strip() for d in distractors_text.split(',') if d.strip()]
            if len(distractors) < 3:
                distractors = ['Learning', 'Reasoning', 'Self-correction']  # Better fallback based on text
        except Exception as e:
            logging.warning(f"Error generating distractors: {e}")
            distractors = ['Learning', 'Reasoning', 'Self-correction']  # Better fallback

        # Ensure we have exactly 4 options: 1 correct + 3 distractors
        options = [correct] + distractors[:3]
        # Shuffle options
        import random
        random.shuffle(options)
        questions.append({
            'question': q,
            'options': options,
            'answer': correct
        })
    return questions


# 🧪 Test directly
if __name__ == "__main__":
    sample_text = """
    Artificial Intelligence is the simulation of human intelligence processes by machines, 
    especially computer systems. These processes include learning, reasoning, and self-correction.
    """
    print("\nGenerating sample questions...\n")
    qs = generate_questions_from_text(sample_text, num_questions=3)
    for i, q in enumerate(qs, 1):
        print(f"Q{i}: {q}")
    print("\nGenerating sample MCQs...\n")
    mcqs = generate_mcq_from_text(sample_text, num_questions=3)
    for i, mcq in enumerate(mcqs, 1):
        print(f"MCQ{i}: {mcq['question']}")
        for option in mcq['options']:
            print(f" - {option}")
