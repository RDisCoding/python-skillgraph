from database import KnowledgeGraph

def force_repair():
    kg = KnowledgeGraph()
    
    print("🔧 STARTING REPAIR...")
    
    with kg.driver.session() as session:
        # 1. NUKE EVERYTHING (Clean State)
        print("💥 Wiping database...")
        session.run("MATCH (n) DETACH DELETE n")
        
        # 2. Create Concepts
        print("🌱 Creating Concepts...")
        concepts = ["Variables", "Loops", "Functions", "Recursion"]
        for c in concepts:
            session.run("MERGE (c:Concept {name: $name})", name=c)
            
        # 3. Create Questions AND Links (The part that was broken)
        print("🔗 creating Questions & Links...")
        
        questions = [
            # (Text, Difficulty, Concept_Name)
            ("Create a variable x = 10", "Easy", "Variables"),
            ("Swap values of a and b", "Medium", "Variables"),
            ("Print numbers 0 to 5", "Easy", "Loops"),
            ("Write an infinite loop", "Medium", "Loops"),
            ("Define a function named hello", "Easy", "Functions"),
            ("Write a function with return value", "Medium", "Functions"),
            ("Write a recursive factorial", "Hard", "Recursion"),
            ("Recursive print function", "Easy", "Recursion")
        ]
        
        for q_text, difficulty, concept_name in questions:
            # We run this as a single atomic transaction to GUARANTEE the link
            query = """
            MATCH (c:Concept {name: $c_name})
            MERGE (q:Question {text: $q_text})
            SET q.difficulty = $diff
            MERGE (q)-[:TESTS]->(c)
            """
            session.run(query, c_name=concept_name, q_text=q_text, diff=difficulty)
            print(f"   -> Linked '{difficulty}' question to '{concept_name}'")

        # 4. FINAL VERIFICATION
        print("\n🔎 VERIFYING...")
        result = session.run("MATCH (q:Question)-[:TESTS]->(c:Concept) RETURN count(q) as total").single()
        count = result["total"]
        
        if count == 0:
            print("❌ FAILURE: Still no relationships created.")
        else:
            print(f"✅ SUCCESS: {count} relationships active. System is ready.")

    kg.close()

if __name__ == "__main__":
    force_repair()