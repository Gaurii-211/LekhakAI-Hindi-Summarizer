from huggingface_hub import HfApi

api = HfApi()

api.upload_folder(
    folder_path="models/summarizer/hindi-gov-summarizer",
    repo_id="Gauriigg/hindi-summarizer",
    repo_type="model"
)

print("✅ Model uploaded successfully")
