# %%
import asyncio
import os
from openai import AsyncAzureOpenAI, AsyncOpenAI, AzureOpenAI
from azure.identity import AzureCliCredential, get_bearer_token_provider
import re
scope = "api://trapi/.default"
credential = get_bearer_token_provider(AzureCliCredential(),scope)

instance = 'gcr/shared' # See https://aka.ms/trapi/models for the instance name
endpoint = f'https://trapi.research.microsoft.com/{instance}'
# modelName = 'gpt-4o'  # Ensure this is a valid model name
modelName = 'gpt-4.1'  # Ensure this is a valid model name
modelVersion = '2025-04-14'  # Ensure this is a valid model version
# deployment_name = re.sub(r'[^\w-]', '', f'{modelName}_{modelVersion}')
deployment_name = 'gpt-4.1_2025-04-14'
# api_version = 'preview'  # Ensure this is a valid API version see: https://learn.microsoft.com/en-us/azure/ai-services/openai/api-version-deprecation#latest-ga-api-release
api_version = '2024-12-01-preview'  # Ensure this is a valid API version see: https://learn.microsoft.com/en-us/azure/ai-services/openai/api-version-deprecation#latest-ga-api-release
# %%
# async def main():
#     client = AsyncAzureOpenAI(
#             azure_endpoint=endpoint,
#             azure_ad_token_provider=credential,
#             api_version=api_version,
#         )

#     response = await client.chat.completions.create(
#         model=deployment_name, # replace with your model deployment name 
#         messages= [{
#             "role": "user",
#             "content": "Hello, how are you?"
#         }]
#     )
#     print(response);

# asyncio.run(main())

# %%
def main():
    client = AzureOpenAI(
            azure_endpoint=endpoint,
            azure_ad_token_provider=credential,
            api_version=api_version,
        )

    response = client.chat.completions.create(
        model=deployment_name, # replace with your model deployment name 
        messages= [{
            "role": "user",
            "content": "Hello, how are you?"
        }]
    )
    print(response);

main()

 