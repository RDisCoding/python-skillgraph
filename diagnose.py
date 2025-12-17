from database import KnowledgeGraph

kg = KnowledgeGraph()

print("🔍 DIAGNOSTIC REPORT")
print("====================")

with kg.driver.session() as session:
    # 1. Check Connection
    print("✅ Connected to Neo4j")
    
    # 2. Count Nodes
    count = session.run("MATCH (n) RETURN count(n) as c").single()["c"]
    print(f"📊 Total Nodes: {count}")
    
    if count == 0:
        print("❌ DATABASE IS EMPTY! (Run seed.py again)")
    else:
        # 3. List all Questions available
        print("\n📝 Questions found in DB:")
        result = session.run("""
            MATCH (q:Question)-[:TESTS]->(c:Concept)
            RETURN c.name as concept, q.difficulty as diff, q.text as text
        """)
        
        found_any = False
        for record in result:
            found_any = True
            print(f"   - [{record['concept']}] ({record['diff']}): {record['text'][:30]}...")
            
        if not found_any:
            print("❌ No Questions linked to Concepts found!")

kg.close()