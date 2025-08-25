import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments
)
from peft import LoraConfig, prepare_model_for_kbit_training
from trl import SFTTrainer
import os

# --- Configuration for Fast and Local Training ---
# Use the local path where you downloaded the model
model_id = "./local-falcon-7b"
adapter_output_dir = "./sql-specialist-adapter"
dataset_text_field = "text"  # Ensure this matches your JSONL file column name

# 1. Load the JSONL Dataset
dataset = load_dataset("json", data_files="formatted_finetuning_data.jsonl", split="train")
print(f"Loaded dataset with {len(dataset)} examples.")

# 2. Configure 4-bit Quantization (QLoRA)
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True,
)

# 3. Load Model and Tokenizer from the local folder
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=bnb_config,
    device_map="auto",
    trust_remote_code=True,
    local_files_only=True  # This parameter ensures it only looks for local files
)
# This is crucial for QLoRA fine-tuning
model = prepare_model_for_kbit_training(model)
model.config.use_cache = False

tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"

# 4. Define and Apply LoRA Configuration
peft_config = LoraConfig(
    lora_alpha=16,
    lora_dropout=0.05,
    r=8,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=["query_key_value", "dense", "dense_h_to_4h", "dense_4h_to_h"]
)

# 5. Set Training Arguments
training_args = TrainingArguments(
    output_dir=adapter_output_dir,
    num_train_epochs=1,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=8,
    optim="paged_adamw_8bit",
    save_strategy="epoch",
    logging_strategy="steps",
    logging_steps=10,
    learning_rate=1e-4,
    fp16=True,
    max_grad_norm=0.3,
    warmup_ratio=0.03,
    group_by_length=True,
    report_to="none",
    eval_strategy="no",
    ddp_find_unused_parameters=False,
)

# 6. Initialize the Trainer
trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    peft_config=peft_config,
    tokenizer=tokenizer,
    args=training_args,
    max_seq_length=512,
    dataset_text_field=dataset_text_field,
)

# 7. Train the model
print("Starting training...")
trainer.train()

# 8. Save the Adapter
print("Training complete! Saving adapter...")
trainer.model.save_pretrained(adapter_output_dir)

print("Adapter saved successfully!")