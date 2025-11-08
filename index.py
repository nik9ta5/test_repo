import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

device = "cuda" if torch.cuda.is_available() else "cpu"

model_name = "Qwen/Qwen3-4B-Thinking-2507"
model_name_without_thinking = "Qwen/Qwen3-4B-Instruct-2507"


print(device, model_name)


tokenizer = AutoTokenizer.from_pretrained(
    model_name_without_thinking,
    cache_dir="./models_cache"
)

model = AutoModelForCausalLM.from_pretrained(
    model_name_without_thinking,
    load_in_8bit=True,
    # device_map="auto",
    cache_dir="./models_cache",
    # torch_dtype=torch.float16,
)


if __name__ == "__main__":

    input_text = "Привет, кто ты? Ответь на русском"
    tokenize_prompt = tokenizer(
        input_text,
        return_tensors="pt",
        truncation=True,
        max_length=128,
        add_special_tokens=True
    ).to(device)

    print(tokenize_prompt['input_ids'].shape)
    print(tokenize_prompt)

    print("================")
    out_model = model.generate(
        input_ids = tokenize_prompt['input_ids'],
        attention_mask = tokenize_prompt['attention_mask'],
        max_new_tokens = 64
    )
    print(out_model)

    decode_out_model = tokenizer.batch_decode(
        out_model, 
        skip_special_tokens=True
    )

    print(decode_out_model)
