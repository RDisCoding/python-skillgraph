from database import KnowledgeGraph

kg = KnowledgeGraph()

print("=== ALL QUESTIONS IN DATABASE ===")
with kg.driver.session() as session:
    result = session.run("""
        MATCH (q:Question)-[:TEST]->(c:Concept)
        RETURN q.text as text, q.difficulty as difficulty, c.name as concept
    """)
    
    for record in result:
        print(f"Concept: {record['concept']}")
        print(f"  Difficulty: '{record['difficulty']}'")
        print(f"  Question: {record['text'][:50]}...")
        print()

print("\n=== ALL CONCEPTS ===")
with kg.driver.session() as session:
    result = session.run("MATCH (c:Concept) RETURN c.name as name")
    for record in result:
        print(f"  - {record['name']}")

print("\n=== TESTING QUERY ===")
# Try to get a question we KNOW exists
test_result = kg.get_question("Easy", "Variables")
print(f"get_question('Easy', 'Variables'): {test_result}")

test_result2 = kg.get_question("Easy", "Loops")
print(f"get_question('Easy', 'Loops'): {test_result2}")

kg.close()
