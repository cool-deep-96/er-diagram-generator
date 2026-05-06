import json
import os
import urllib.error
import urllib.request
from typing import Any, cast

from app.config.settings import (
    HF_DEVICE,
    HF_LOCAL_FILES_ONLY,
    HF_MAX_NEW_TOKENS,
    HF_MODEL,
    HF_TEMPERATURE,
    LLM_PROVIDER,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT_SECONDS,
    OLLAMA_URL,
)


class LocalLLMClient:
    def __init__(self, provider: str = LLM_PROVIDER):
        self.provider = provider.lower()
        self._hf_pipeline = None
        self._hf_tokenizer = None

    def infer_er_details(self, text: str, candidates: dict, retrieved: list | None = None):
        if self.provider == "none":
            return self._unavailable("SLM disabled by LLM_PROVIDER=none.")

        prompt = self._build_prompt(text, candidates, retrieved or [])

        if self.provider == "huggingface":
            return self._infer_huggingface(prompt)

        if self.provider == "ollama":
            return self._infer_ollama(prompt)

        return self._unavailable(f"Unknown LLM_PROVIDER={self.provider}; used fallback pipeline.")

    def _infer_ollama(self, prompt: str):
        try:
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.1},
            }
            request = urllib.request.Request(
                f"{OLLAMA_URL.rstrip('/')}/api/generate",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
                raw = json.loads(response.read().decode("utf-8"))
            parsed = self._safe_json(raw.get("response", "{}"))
            parsed["provider"] = "ollama"
            return parsed
        except (OSError, urllib.error.URLError, json.JSONDecodeError, TimeoutError):
            return self._unavailable("Ollama unavailable; used rule, dependency, and RAG fallback.")

    def _infer_huggingface(self, prompt: str):
        try:
            pipe = cast(Any, self._get_huggingface_pipeline())
            messages = [
                {"role": "system", "content": "Return valid JSON only."},
                {"role": "user", "content": prompt},
            ]

            tokenizer = self._hf_tokenizer
            if tokenizer is None:
                raise RuntimeError("Hugging Face tokenizer was not initialized.")

            apply_chat_template = getattr(tokenizer, "apply_chat_template", None)
            if callable(apply_chat_template):
                model_input = apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                )
            else:
                model_input = prompt

            outputs = pipe(
                model_input,
                max_new_tokens=HF_MAX_NEW_TOKENS,
                do_sample=HF_TEMPERATURE > 0,
                temperature=HF_TEMPERATURE,
                return_full_text=False,
            )
            generated = outputs[0].get("generated_text", "")
            parsed = self._safe_json(generated)
            parsed["provider"] = "huggingface"
            return parsed
        except Exception as exc:
            return self._unavailable(
                f"Hugging Face inference unavailable ({exc.__class__.__name__}: {exc}); used rule, dependency, and RAG fallback."
            )

    def _get_huggingface_pipeline(self):
        if self._hf_pipeline is not None:
            return self._hf_pipeline

        import torch
        from huggingface_hub import snapshot_download
        from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

        model_path = self._resolve_hf_model_path(snapshot_download)
        tokenizer = AutoTokenizer.from_pretrained(
            model_path,
            local_files_only=HF_LOCAL_FILES_ONLY,
        )

        model_kwargs = {}
        if HF_DEVICE == "auto":
            model_kwargs["device_map"] = "auto"
        elif HF_DEVICE == "cuda":
            model_kwargs["device_map"] = {"": 0}
        elif HF_DEVICE == "cpu":
            model_kwargs["device_map"] = "cpu"

        if torch.cuda.is_available() and HF_DEVICE != "cpu":
            model_kwargs["torch_dtype"] = torch.float16

        model = AutoModelForCausalLM.from_pretrained(
            model_path,
            local_files_only=HF_LOCAL_FILES_ONLY,
            **model_kwargs,
        )
        self._hf_pipeline = pipeline("text-generation", model=model, tokenizer=tokenizer)
        self._hf_tokenizer = tokenizer
        return self._hf_pipeline

    def _resolve_hf_model_path(self, snapshot_download):
        if os.path.exists(HF_MODEL):
            return HF_MODEL

        if HF_LOCAL_FILES_ONLY:
            return snapshot_download(HF_MODEL, local_files_only=True)

        return snapshot_download(HF_MODEL)

    def _build_prompt(self, text: str, candidates: dict, retrieved: list):
        compact_docs = [
            {
                "text": item.get("text", ""),
                "type": item.get("type", "unknown"),
                "confidence": item.get("confidence", 0.0),
            }
            for item in retrieved[:8]
        ]
        return f"""
You are an ER modeling assistant. Infer ER diagram structure from the sentence.
Return only valid JSON. Do not include markdown or explanation.

Input sentence:
{text}

Candidates from NLP:
{json.dumps(candidates)}

Relevant knowledge:
{json.dumps(compact_docs)}

JSON schema:
{{
  "entities": [{{"name": "entity_name", "confidence": 0.0}}],
  "relationships": [
    {{
      "source": "source_entity",
      "target": "target_entity",
      "name": "relationship_name",
      "cardinality": "1:1|1:N|N:1|M:N|unknown",
      "strength": "strong|weak|unknown",
      "confidence": 0.0
    }}
  ],
  "attributes": [{{"entity": "entity_name", "name": "attribute_name", "confidence": 0.0}}],
  "warnings": []
}}
"""

    def _safe_json(self, text: str):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}")
            if start == -1 or end == -1:
                raise
            parsed = json.loads(text[start : end + 1])
        parsed["available"] = True
        return parsed

    def _unavailable(self, warning: str):
        return {
            "available": False,
            "provider": self.provider,
            "entities": [],
            "relationships": [],
            "attributes": [],
            "warnings": [warning],
        }
