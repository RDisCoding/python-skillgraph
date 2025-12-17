from database import KnowledgeGraph

kg = KnowledgeGraph()

print("=== CHECKING DATABASE CONTENTS ===\n")

# Check all concepts
print("📚 CONCEPTS:")
with kg.driver.session() as session:
    result = session.run("MATCH (c:Concept) RETURN c.name as name")
    concepts = [record["name"] for record in result]
    for c in concepts:
        print(f"  - {c}")

print("\n❓ QUESTIONS:")
with kg.driver.session() as session:
    result = session.run("""
        MATCH (q:Question)-[:TEST]->(c:Concept)
        RETURN q.text as text, q.difficulty as difficulty, c.name as concept
    """)
    questions = list(result)
    for q in questions:
        print(f"  [{q['difficulty']}] {q['concept']}: {q['text'][:50]}...")

print("\n🔍 TESTING get_question():")
test_cases = [
    ("Easy", "Variables"),
    ("Easy", "Loops"),
    ("Medium", "Loops"),
    ("easy", "Variables"),  # lowercase
    ("EASY", "Variables"),  # uppercase
]

for diff, concept in test_cases:
    result = kg.get_question(diff, concept)
    status = "✅ FOUND" if result else "❌ NOT FOUND"
    print(f"  {status}: get_question('{diff}', '{concept}')")

kg.close()
