from openai import AsyncAzureOpenAI, AsyncOpenAI, AzureOpenAI
from azure.identity import AzureCliCredential, get_bearer_token_provider
import httpx
scope = "api://trapi/.default"
credential = get_bearer_token_provider(AzureCliCredential(),scope)

instance = 'gcr/shared' # See https://aka.ms/trapi/models for the instance name
endpoint = f'https://trapi.research.microsoft.com/{instance}'
deployment_name = 'gpt-4.1_2025-04-14'

# api_version = '2024-12-01-preview'  # Ensure this is a valid API version see: https://learn.microsoft.com/en-us/azure/ai-services/openai/api-version-deprecation#latest-ga-api-release
api_version = '2024-12-01-preview'  # Ensure this is a valid API version see: https://learn.microsoft.com/en-us/azure/ai-services/openai/api-version-deprecation#latest-ga-api-release

client = AsyncAzureOpenAI(
    azure_endpoint=endpoint,
    azure_ad_token_provider=credential,
    api_version=api_version,
    http_client=httpx.AsyncClient(verify=False)
)

from agents import set_default_openai_api, set_default_openai_client, Runner, Agent, handoff, HandoffInputData
set_default_openai_api("chat_completions") 
set_default_openai_client(client, False)