import litellm
import time
from app.config import settings

MODEL_CHAIN = [
    {
        "model": "groq/llama-3.1-8b-instant",
        "api_key": settings.groq_api_key,
        "name": "Groq LLaMA 3.1 8B"
    },
    {
        "model": "gemini/gemini-1.5-flash",
        "api_key": settings.gemini_api_key,
        "name": "Gemini 1.5 Flash"
    },
    {
        "model": "groq/llama-3.3-70b-versatile",
        "api_key": settings.groq_api_key,
        "name": "Groq LLaMA 3.3 70B Fallback"
    }
]


async def stream_with_fallback(messages: list):
    last_error = None

    for model_config in MODEL_CHAIN:
        try:
            print(f"🤖 Trying model: {model_config['name']}")

            response = await litellm.acompletion(
                model=model_config["model"],
                messages=messages,
                stream=True,
                api_key=model_config["api_key"],
                timeout=15
            )

            # Collect chunks — if this fails mid-stream we catch it
            chunks = []
            async for chunk in response:
                delta = chunk.choices[0].delta.content
                if delta:
                    chunks.append(delta)

            # Success — yield all chunks
            model_name = model_config["name"]
            print(f"✅ Model {model_name} succeeded")
            for chunk in chunks:
                yield chunk, False, model_name

            yield "", True, model_name
            return  # Exit after first success

        except Exception as e:
            last_error = e
            print(f"⚠️ Model {model_config['name']} failed: {str(e)[:120]}")
            continue

    raise Exception(f"All models failed. Last error: {last_error}")