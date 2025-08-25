import json
from transformers import AutoTokenizer

# Initialize the tokenizer for the model we're using
model_name = "codellama/CodeLlama-7b-Instruct-hf"
tokenizer = AutoTokenizer.from_pretrained(model_name)
tokenizer.pad_token = tokenizer.eos_token  # Set padding token

# Load your raw dataset
with open("dataset.jsonl", "r") as f:
    data = [json.loads(line) for line in f]

# Format each example into the instruction template
formatted_data = []
for example in data:
    # Use the correct key names from your dataset
    # Replace 'question' and 'sql_query' with your actual key names
    text = f"<s>[INST] {example['question']} [/INST] {example['sql']} </s>"
    formatted_data.append({"text": text})

# Save the formatted data
with open("formatted_finetuning_data.jsonl", "w") as f:
    for entry in formatted_data:
        f.write(json.dumps(entry) + "\n")

print("Dataset formatted successfully!")