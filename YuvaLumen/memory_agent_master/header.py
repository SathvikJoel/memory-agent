from openai import AsyncAzureOpenAI
from azure.identity import AzureCliCredential, get_bearer_token_provider
import asyncio
# import agentops

scope = "api://trapi/.default"
credential = get_bearer_token_provider(AzureCliCredential(),scope)

deployment_name = "gpt-4o_2024-11-20" # "gpt-4o"
endpoint = f'https://trapi.research.microsoft.com/msri'
api_version = '2024-02-15-preview'  # Ensure this is a valid API version see: https://learn.microsoft.com/en-us/azure/ai-services/openai/api-version-deprecation#latest-ga-api-release

client = AsyncAzureOpenAI(
    azure_endpoint=endpoint,
    azure_ad_token_provider=credential,
    api_version=api_version,
)

from agents import set_default_openai_api, set_default_openai_client
set_default_openai_api("chat_completions") 
set_default_openai_client(client, False)
print("Set default client")