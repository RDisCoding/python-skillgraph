from database import KnowledgeGraph

def seed_database():
    kg = KnowledgeGraph()
    
    # 1. WIPE EVERYTHING (Start fresh)
    # This deletes all nodes and relationships. Dangerous in prod, good for dev.
    print("⚠️  Wiping Database...")
    with kg.driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")

    # 2. Add Concepts (The Knowledge Tree)
    concepts = [
        "Python Basics", 
        "Variables", 
        "Control Flow", 
        "Loops", 
        "Functions", 
        "Lists",
        "Recursion"
    ]
    
    print("🌱 Planting Concepts...")
    for c in concepts:
        kg.add_concept(c)

    # 3. Link Concepts (The Dependency Graph)
    # (Child) -> (Parent)
    dependencies = [
        ("Variables", "Python Basics"),
        ("Control Flow", "Variables"),
        ("Loops", "Control Flow"),
        ("Lists", "Variables"),
        ("Functions", "Control Flow"),
        ("Recursion", "Functions")  # Recursion needs Functions first!
    ]
    
    print("🔗 Linking Dependencies...")
    for child, parent in dependencies:
        kg.add_dependency(child, parent)

    # 4. Add Interview Questions (The "Test Bank")
    print("❓ Adding Questions...")
    
    # Questions for Variables
    kg.add_question(
        "Create a variable x equal to 10.", 
        "Easy", 
        "Variables"
    )
    
    # Questions for Loops
    kg.add_question(
        "Write a for loop that prints numbers 1 to 10.", 
        "Easy", 
        "Loops"
    )
    kg.add_question(
        "Write a while loop that stops when x > 100.", 
        "Medium", 
        "Loops"
    )

    # Questions for Functions
    kg.add_question(
        "Define a function named 'greet' that prints 'Hello'.", 
        "Easy", 
        "Functions"
    )

    # Questions for Recursion (The Hard Stuff)
    kg.add_question(
        "Write a recursive function to calculate factorial.", 
        "Hard", 
        "Recursion"
    )

    print("✅ Database Seeded Successfully!")
    kg.close()

if __name__ == "__main__":
    seed_database()