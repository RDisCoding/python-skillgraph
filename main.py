from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sandbox import Sandbox
from database import KnowledgeGraph
from judge import AIJudge
from postgres_db import PostgresDB

app = FastAPI()

# --- Initialize The Stack ---
print("🚀 Starting System...")
sandbox = Sandbox()
kg = KnowledgeGraph()
judge = AIJudge()
pg = PostgresDB()
print("Full Stack Online: Docker + Neo4j + Postgres + Local AI")

# --- Data Models ---
class CodeRequest(BaseModel):
    code: str
    language: str = "python"

class QuestionRequest(BaseModel):
    difficulty: str
    concept: str

class AnswerSubmission(BaseModel):
    user_id: str
    question: str
    concept: str
    code: str

# --- Routes ---

@app.get("/health")
async def health_check():
    return {"status": "alive", "engine": "docker-sandbox"}

@app.post("/execute")
async def execute_code(request: CodeRequest):
    try:
        output = sandbox.run_code(request.code)
        return {
            "status": "success", 
            "output": output, 
            "language": request.language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/get-question")
async def get_interview_question(request: QuestionRequest):
    # Note: Check arguments order in your database.py 
    # (Usually concept comes first, check your definition!)
    question = kg.get_question(request.difficulty, request.concept)
    
    if not question:
        raise HTTPException(status_code=404, detail="No question found for that concept/difficulty.")
    
    return {
        "success": "success",
        "question": question["text"],
        "topic": request.concept
    }

@app.post("/submit")
async def submit_answer(request: AnswerSubmission):
    print(f"running code for User: {request.user_id}...")
    
    # 1. EXECUTE
    exec_result = sandbox.run_code(request.code)
    
    if "Error" in exec_result:
        # Log the crash to Postgres
        pg.log_submission(request.user_id, request.question, request.code, "ERROR")
        return {
            "verdict": "ERROR",
            "feedback": "Your code crashed or timed out.",
            "output": exec_result
        }

    # 2. EVALUATE
    print("Judging submission...")
    assessment = judge.evaluate_submission(
        question=request.question,
        user_code=request.code,
        execution_output=exec_result
    )
    
    verdict = assessment.get("verdict", "FAIL")

    # 3. LOGGING (Postgres) -- NEW
    # We log the attempt immediately for analytics
    pg.log_submission(request.user_id, request.question, request.code, verdict)

    # 4. UPDATE & RECOMMEND -- NEW
    next_recommendation = None

    if verdict == "PASS":
        # A. Mark Mastery in Graph
        kg.mark_mastery(request.user_id, request.concept)
        
        # B. Calculate Next Step (Adaptive Learning)
        # This asks the graph: "What opens up now that I know X?"
        next_concept = kg.get_next_recommended_concept(request.user_id)
        
        if next_concept:
            # C. Fetch the actual question text for the new topic
            # We default to "Easy" when starting a new concept
            next_q_data = kg.get_question("Easy", next_concept)
            
            if next_q_data:
                next_recommendation = {
                    "topic": next_concept,
                    "question": next_q_data["text"],
                    "difficulty": "Easy",
                    "message": f"Great job! Moving you up to {next_concept}."
                }
        else:
            # If next_concept is None, it means they finished the whole tree!
            next_recommendation = {"message": "You have mastered the entire graph! 🎉"}

    return {
        "sandbox_output": exec_result,
        "ai_assessment": assessment,
        "next_step": next_recommendation # The UI will use this to auto-refresh
    }