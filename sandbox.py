import docker
from docker.errors import ContainerError, ImageNotFound

class Sandbox:
    def __init__(self):
        try:
            self.client = docker.from_env()
        except Exception as e:
            print("Error while checking if docker is running...")
            raise e
        
    def run_code(self, user_code:str):
        cmd = ["python", "-c", user_code]
        
        # 2. Run the container
        # 'image': The blueprint we use (python:3.9-slim is small and fast)
        # 'command': What to run inside
        # 'mem_limit': restrict RAM so they can't crash your server (128MB)
        # 'network_disabled': Security! No internet access for the code.
        # 'detach=True': Run in background so we can wait/timeout manually
        try:
            container = self.client.containers.run(
                image="python:3.9-slim",
                mem_limit="128m",
                command=cmd,
                network_disabled=True,
                detach=True
            )
            
            try:
                container.wait(timeout=5)
                log = container.logs()
                return log.decode("utf-8")

            except Exception as e:
                container.kill()
                return "Error: Execution timed out (infinite loop detected)..."
            
            finally:
                container.remove()
        
        except ImageNotFound:
            return "Error: Docker image 'python:3.9-slim' not found. Please pull it first..."
        
        except Exception as e:
            return f"System Error: {str(e)}..."
        
if __name__ == "__main__":
    sandbox = Sandbox()
    
    print("Test 1: Math")
    print(sandbox.run_code("print(5+5)"))
    
    print("\nTest 2: Timeout")
    print(sandbox.run_code("while True: pass"))