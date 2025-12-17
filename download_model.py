from huggingface_hub import hf_hub_download

model_name = "microsoft/Phi-3-mini-4k-instruct-gguf"
model_file = "Phi-3-mini-4k-instruct-q4.gguf"

print(f"Downloading {model_name}...")
model_path = hf_hub_download(
    repo_id=model_name,
    filename=model_file,
    local_dir="./models"
)

print(f"Model saved to: {model_path}")