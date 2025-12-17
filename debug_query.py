from database import KnowledgeGraph

kg = KnowledgeGraph()

print("=== Testing get_question ===")
print("\nTest 1: Variables, Easy")
result = kg.get_question("Easy", "Variables")
print(f"Result: {result}")

print("\nTest 2: Loops, Easy")
result = kg.get_question("Easy", "Loops")
print(f"Result: {result}")

print("\n=== What's actually in the database? ===")
query = """
MATCH (q:Question)-[:TEST]->(c:Concept)
RETURN q.text as question, q.difficulty as difficulty, c.name as concept
"""
with kg.driver.session() as session:
    results = session.run(query)
    for record in results:
        print(f"'{record['question'][:50]}...' | Difficulty: {record['difficulty']} | Concept: {record['concept']}")

kg.close()
