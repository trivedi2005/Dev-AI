import os

def save_generated_code_to_file(response_data: dict) -> str:
    output_dir = "generated_output"
    os.makedirs(output_dir, exist_ok=True)
    
    filename = response_data.get("filename", "generated_app.py")
    code_content = response_data.get("code", "")
    
    file_path = os.path.join(output_dir, filename)
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(code_content)
        
    return file_path