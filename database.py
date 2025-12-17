from neo4j import GraphDatabase
import os

class KnowledgeGraph:
    def __init__(self, uri=None, user=None, password=None):
        #connect to the driver
        uri = uri or os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        user = user or os.getenv('NEO4J_USER', 'neo4j')
        password = password or os.getenv('NEO4J_PASSWORD', '')
        self.driver = GraphDatabase.driver(uri=uri, auth=(user, password))
        
    def close(self):
        self.driver.close()
        
    def add_concept(self, concept_name:str):
        query = """
        MERGE (c:Concept {name: $name})
        RETURN c.name as name
        """
        
        with self.driver.session() as session:
            result = session.run(query, name=concept_name)
            return result.single()["name"]
        
    def add_dependency(self,concept_a:str, concept_b:str):
        query = """
        MATCH (a:Concept {name: $name_a})
        MATCH (b:Concept {name: $name_b})
        MERGE (a)-[:REQUIRES]->(b)
        RETURN a, b
        """
        
        with self.driver.session() as session:
            result = session.run(query, name_a=concept_a, name_b=concept_b)
            return f"Linked {concept_a} -> {concept_b}"
        
    def add_question(self, question_text: str, difficulty: str, target_concept: str):
        query = """
        MATCH (c:Concept {name:$concept})
        MERGE (q:Question {text: $text})
        SET q.difficulty = $difficulty
        MERGE (q)-[:TEST]->(c)
        RETURN q,c
        """
        
        with self.driver.session() as session:
            session.run(query, text=question_text, concept= target_concept, difficulty=difficulty)
            print(f"Added question: '{question_text[:20]}...' -> Tests: {target_concept}")
            
    def get_question(self, difficulty: str, concept: str):
        query = """
        MATCH (q: Question {difficulty:$diff})-[:TEST]->(c:Concept {name:$concept})
        RETURN q.text as text, q.difficulty as difficulty
        LIMIT 1
        """
        
        with self.driver.session() as session:
            result = session.run(query, diff=difficulty, concept=concept)
            record = result.single() 
            if record:
                return {"text": record["text"], "difficulty": record["difficulty"]}
            return None
    
    def mark_mastery(self, user_id: str, concept_name: str):
        query = """
        MERGE (u:User {id:$uid})
        WITH u
        MATCH (c:Concept {name:$name})
        MERGE (u)-[:MASTERED]->(c)
        RETURN u,c
        """
        
        with self.driver.session() as session:
            session.run(query, uid=user_id, name=concept_name)
            print(f"User {user_id} mastered {concept_name}")
            
    def get_next_recommended_concept(self, user_id:str):
        query = """
        // 1. Find concepts user has ALREADY mastered
        MATCH (u:User {id: $uid})-[:MASTERED]->(known:Concept)
        
        // 2. Find concepts that require those known concepts
        MATCH (known)<-[:REQUIRES]-(target:Concept)
        
        // 3. Exclude concepts the user has already mastered
        WHERE NOT (u)-[:MASTERED]->(target)
        
        RETURN target.name as concept
        LIMIT 1
        """
        # Fallback query: If they know nothing, return the root (Python Basics)
        root_query = """
        MATCH (c:Concept {name: "Python Basics"})
        WHERE NOT (:User {id: $uid})-[:MASTERED]->(c)
        RETURN c.name as concept
        """
        
        with self.driver.session() as session:
            result = session.run(query, uid=user_id).single()
            if result:
                return result["concept"]
            
            root_result = session.run(root_query, uid=user_id).single()
            if root_result:
                return root_result["concept"]
            
            return None
            
        
if __name__ == "__main__":
    kg = KnowledgeGraph()
    
    print("1. Adding Concepts...")
    kg.add_concept("Python Basics")
    kg.add_concept("Loops")
    kg.add_concept("Recursion")
    
    print("2. Linking Concepts...")
    # Logic: To learn Loops, you need Python Basics
    kg.add_dependency("Loops", "Python Basics")
    # Logic: To learn Recursion, you need Loops (arguably)
    kg.add_dependency("Recursion", "Loops")
    
    print("Knowledge Graph updated")
    kg.close()