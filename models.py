import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

# ================= LLM (Qwen) =================

model_name = "Qwen/Qwen2.5-1.5B-Instruct"

_tokenizer = None
_llm_model = None

def _get_llm():
    global _tokenizer, _llm_model
    if _llm_model is None:
        _tokenizer = AutoTokenizer.from_pretrained(model_name)
        _llm_model = AutoModelForCausalLM.from_pretrained(
            model_name,
            dtype=torch.float32,   # float32 for CPU-only (float16 needs GPU)
            device_map="cpu"       # force CPU, avoids disk offload crash
        )
    return _tokenizer, _llm_model


def explain_difference(source_text: str, given_translation: str) -> str:
    messages = [
        {
            "role": "system",
            "content": "You are a professional translation analysis assistant."
        },
        {
            "role": "user",
            "content": f"""
            Compare the SOURCE TEXT and the GIVEN TRANSLATION.
            Explain how they differ in meaning, tone, or information.
            Do not give a verdict. Only explanation.

            SOURCE TEXT:
            {source_text}

            GIVEN TRANSLATION:
            {given_translation}
            """
        }
    ]

    tokenizer, llm_model = _get_llm()
    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    tokenizer, llm_model = _get_llm()

    inputs = tokenizer(text, return_tensors="pt").to(llm_model.device)
    input_length = inputs["input_ids"].shape[1]

    outputs = llm_model.generate(
        **inputs,
        max_new_tokens=200,
        do_sample=False
        # temperature removed: incompatible with do_sample=False in newer transformers
    )

    # Strip the prompt tokens — only decode the newly generated tokens
    generated_tokens = outputs[0][input_length:]
    return tokenizer.decode(generated_tokens, skip_special_tokens=True)


# ================= SIMILARITY (COMET-KIWI) =================

_comet_model = None


def _get_comet_model():
    global _comet_model
    if _comet_model is None:
        from comet import download_model, load_from_checkpoint
        model_path = download_model("Unbabel/wmt22-cometkiwi-da")
        _comet_model = load_from_checkpoint(model_path)
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _comet_model.to(device)
    return _comet_model


def similarity(source: str, translation: str) -> float:
    """
    Returns COMET-KIWI quality score (0–1)
    """
    data = [{"src": source, "mt": translation}]

    comet_model = _get_comet_model()
    device = "cuda" if torch.cuda.is_available() else "cpu"

    with torch.no_grad():
        scores = comet_model.predict(
            data,
            batch_size=1,
            gpus=1 if device == "cuda" else 0
        )

    return round(scores["scores"][0], 4)


# ================= RUN ALL MODELS =================

# Model 1 — NLLB
nllb = pipeline(
    "translation",
    model="facebook/nllb-200-distilled-600M",
    tokenizer="facebook/nllb-200-distilled-600M",
    device=-1
)


def translate_nllb(text: str) -> str:
    return nllb(text, src_lang="hin_Deva", tgt_lang="eng_Latn")[0]["translation_text"]


# Model 2 — OPUS
opus = pipeline(
    "translation",
    model="Helsinki-NLP/opus-mt-hi-en",
    device=-1
)


def translate_opus(text: str) -> str:
    return opus(text)[0]["translation_text"]


def run_all_models(text: str) -> list:
    return [
        {"model": "NLLB", "translation": translate_nllb(text)},
        {"model": "OPUS", "translation": translate_opus(text)}
    ]
