import json
from llama_cpp import Llama

class AIJudge:
    def __init__(self, model_path="./models/Phi-3-mini-4k-instruct-q4.gguf"):
        print("Loading the model...")
        try:
            self.llm = Llama(
                model_path=model_path,
                n_ctx=2048, #2048 tokens ~ roughly 1.5k words
                verbose=False # just to hide the logs 
            )
            print("Model loaded")
        except Exception as e:
            raise ValueError(f"Could not load model...")
    
    def evaluate_submission(self, question: str, user_code: str, execution_output: str):
        prompt = f"""<|user|>
            You are a strict Technical Interviewer. 
            Evaluate this Python code submission.

            QUESTION: {question}
            CODE: 
            {user_code}

            OUTPUT FROM SANDBOX:
            {execution_output}

            Your task:
            1. Did the code solve the problem?
            2. Did it run without errors?

            Reply strictly in JSON format:
            {{
            "verdict": "PASS" or "FAIL",
            "feedback": "Short reason why",
            "concepts_used": ["List", "Concept"]
            }}
            <|end|>
            <|assistant|>"""
        
        output = self.llm(prompt, max_tokens=200, stop=["<|end|>"], echo=False)
        
        response_text = output['choices'][0]['text'].strip()
        
        try:
            start = response_text.find('{')
            end = response_text.find('}')+1
            json_str = response_text[start:end]
            return json.loads(json_str)
        
        except Exception:
            return {
                "verdict": "ERROR", 
                "feedback": "AI output invalid JSON", 
                "raw_output": response_text
            }
            
if __name__ == "__main__":
    judge = AIJudge()

    print("Assessing submission locally...")
    result = judge.evaluate_submission(
        question="Print numbers 1 to 5",
        user_code="for i in range(1, 6): print(i)",
        execution_output="1\n2\n3\n4\n5\n"
    )
    print(json.dumps(result, indent=2))