from langfuse import Langfuse
from app.config import settings

langfuse = Langfuse(
    public_key=settings.langfuse_public_key,
    secret_key=settings.langfuse_secret_key,
    host=settings.langfuse_host
)

def trace_request(prompt: str, response: str, model: str,
                  latency_ms: float, prompt_tokens: int,
                  completion_tokens: int, cached: bool):
    # Log locally instead of Langfuse
    print(f"📊 TRACE | cached={cached} | latency={round(latency_ms)}ms | tokens_in={prompt_tokens} | tokens_out={completion_tokens} | prompt={prompt[:50]}")