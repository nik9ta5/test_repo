import os
import time
import json
import numpy as np
from llama_cpp import Llama, llama_batch, llama_token, llama_batch_init, llama_batch_free
from tqdm import tqdm
import datetime
from typing import List

from system_prompt import system_instruction


# ========================== ПАРАМЕТРЫ ==========================
#  
# MODEL = "models_cache/Qwen-4B-q4km.gguf" 
MODEL_WITHOUT_THINKING = "models_cache/Qwen-4B-q4km__no_th.gguf"
N_CTX = 4096      # Контекст
N_GPU_LAYERS = 1000  # 0 = только CPU. Установите > 0 для GPU-ускорения (если собрано с CUDA)


# ========================== ФУНКЦИЯ ДЛЯ СОЗДАНИЯ ПРОМПТА ==========================

def create_prompt(system_instruction, text_query):
    prompt = f"""<|im_start|>system\n{system_instruction}<|im_end|>
<|im_start|>user\n{text_query}<|im_end|>
<|im_start|>assistant
"""
    return prompt





# ========================== ТОЧКА ВХОДА ==========================

if __name__ == "__main__":

    # === read facts ===
    facts = []
    with open("./data/all_facts.json", 'r', encoding='utf-8') as file:
        facts = json.load(file)

    # === init model ===
    llm = Llama(
        model_path=MODEL_WITHOUT_THINKING,
        n_ctx=N_CTX,
        n_gpu_layers=N_GPU_LAYERS,
        n_batch=1024,
        verbose=False # Логи загрузки llama.cpp
    )

    try:
        
        start_time_model = time.time()

        # ==================== Последовательная обработка ====================
        answers_json = []
        random_facts = np.random.choice(facts, size=100, replace=False)
        for idx, item in tqdm(enumerate(random_facts), desc="generate answer for questions"):
            llm.reset()

            prompt_for_model = create_prompt(system_instruction, item['question'])
            # print("\n=========== PROMPT ==============")
            # print(prompt_for_model)

            output = llm.create_completion(
                prompt=prompt_for_model,
                max_tokens=64,
                temperature=0.4,
                top_p=0.7,
                repeat_penalty=1.1, # Штраф за повторы
                stop=["<|im_end|>"], 
                stream=False,
                echo=False # Не повторять промпт в ответе
            )

            item["model_answer"] = output["choices"][0]["text"]
            answers_json.append(item)


        # === Вывод времени работы ===
        end_time_model = time.time()
        total_time_generate = end_time_model - start_time_model
        print(f"time generating: {total_time_generate:.2f} s")

        # ========== Сохраняем вывод модели ============
        now = datetime.datetime.now()
        timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
        with open(f"model_outputs/model_out_{timestamp}.json", 'w', encoding='utf-8') as f:
            json.dump(answers_json, f, ensure_ascii=False, indent=4)

    except Exception as e:
        print(f"Критическая ошибка при загрузке: {e}")
        exit()




# ============= Интерактивный формат взаимодействия с моделью =================

# while(True):

#     input_text = input(">>>:")
#     if input_text.strip() == "exit":
#         break
    
#     prompt_for_model = create_prompt(system_instruction, input_text)

#     print("\n\n=========== Prompt ===========")
#     print(prompt_for_model)
#     print("=========== Generate ===========")

#     llm.reset()

#     start_time = time.time()
    
#     # === generate ===
#     stream = llm.create_completion(
#         prompt=prompt_for_model,
#         max_tokens=512,
#         temperature=0.4,
#         top_p=0.7,
#         repeat_penalty=1.1, # Штраф за повторы
#         stop=["<|im_end|>"], 
#         stream=True,
#         echo=False # Не повторять промпт в ответе
#     )

#     full_response = []
#     for out in stream:
#         token = out["choices"][0]["text"]
#         print(token, end="", flush=True) # flush=True гарантирует немедленный вывод
#         full_response.append(token)
    
#     print("\n=========== Full answer ===========")
#     print("".join(full_response))

#     print("=========== Generate info ===========")
#     end_time = time.time()
#     total_tile = end_time - start_time
#     print(f"time generating: {total_tile:.2f} s")