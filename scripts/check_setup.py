"""Loads Qwen2.5-Coder-1.5B in 4-bit on the GPU and asks it one SQL question."""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

MODEL = "Qwen/Qwen2.5-Coder-1.5B-Instruct"

print("PyTorch:", torch.__version__, "| GPU:", torch.cuda.get_device_name(0))

bnb = BitsAndBytesConfig(
    load_in_4bit=True,                      # store weights in 4 bits
    bnb_4bit_quant_type="nf4",              # NF4 = NormalFloat 4, the QLoRA format
    bnb_4bit_compute_dtype=torch.bfloat16,  # do the maths in 16-bit
    bnb_4bit_use_double_quant=True,         # squeeze a little more memory
)
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, quantization_config=bnb, device_map="auto")

messages = [
    {"role": "system", "content": "You write SQLite queries. Reply with SQL only."},
    {"role": "user", "content": "Table singer(name, age, country).\nQuestion: How many singers are older than 30?"},
]
prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = tok(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=60, do_sample=False)
print(tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True))
print(f"VRAM used: {torch.cuda.max_memory_allocated() / 1e9:.2f} GB")