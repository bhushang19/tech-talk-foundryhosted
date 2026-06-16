"""
Hosted Agent — OpenAI Agents SDK on Microsoft Foundry (BYO Pattern)

Bring any agent framework and deploy it as a Foundry Hosted Agent.
The azure-ai-agentserver-responses SDK handles HTTP, SSE, health probes & telemetry.
You just implement one handler function.
"""

import asyncio
import os

from agents import Agent, Runner, OpenAIChatCompletionsModel, set_tracing_disabled
from azure.ai.agentserver.responses import (
    CreateResponse,
    ResponseContext,
    ResponsesAgentServerHost,
    TextResponse,
)
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AsyncAzureOpenAI

load_dotenv()
set_tracing_disabled(disabled=True)  # OAI Agents SDK tracing needs platform.openai.com key

# --- Connection setup ---
_foundry_endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
_model_name = os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"]

# Extract the base endpoint for OpenAI calls (strip /api/projects/... path)
if "/api/projects/" in _foundry_endpoint:
    _azure_endpoint = _foundry_endpoint.split("/api/projects/")[0]
else:
    _azure_endpoint = _foundry_endpoint

# Use API key locally, managed identity in Foundry
_api_key = os.environ.get("FOUNDRY_API_KEY")
if _api_key:
    _openai_client = AsyncAzureOpenAI(
        api_key=_api_key,
        azure_endpoint=_azure_endpoint,
        api_version="2025-04-01-preview",
    )
else:
    _credential = DefaultAzureCredential()
    _token_provider = get_bearer_token_provider(_credential, "https://cognitiveservices.azure.com/.default")
    _openai_client = AsyncAzureOpenAI(
        azure_ad_token_provider=_token_provider,
        azure_endpoint=_azure_endpoint,
        api_version="2025-04-01-preview",
    )

# --- Agent definition (pure OpenAI Agents SDK — no Foundry lock-in) ---
_agent = Agent(
    name="Assistant",
    instructions="You are a friendly assistant. Keep your answers brief.",
    model=OpenAIChatCompletionsModel(model=_model_name, openai_client=_openai_client),
)

# --- BYO Hosting: one decorator, one function, done ---
app = ResponsesAgentServerHost()


@app.response_handler
async def handler(request: CreateResponse, context: ResponseContext, _cancellation_signal: asyncio.Event):
    user_input = await context.get_input_text() or "Hello!"
    result = await Runner.run(_agent, input=user_input)
    return TextResponse(context, request, text=result.final_output)


app.run()
