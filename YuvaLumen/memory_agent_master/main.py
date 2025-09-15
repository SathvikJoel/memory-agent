from memory_utils import memory_agent, QueryContext
from convstore_utils import convstore_agent, ConvstoreContext
from memory_engine import VectorDatabase, QueryEngine, DocumentMetadata
import header
from agents import Runner, ToolCallItem, ToolCallOutputItem, MessageOutputItem
import json
import asyncio

vector_db = VectorDatabase(
    collection_name="conversation_collection",
    persist_directory="./conversation_chroma_db"
)

query_engine = QueryEngine(
    vector_db=vector_db,
)


async def add_conversations():
    conversation_1 = """Ravi: Hey Sathvik, what's the status on the Aurora project's initial user flow diagrams?
    \n\nSathvik: We are finalizing the last few screens. I should have the draft ready for review by end of day today, March 14, 2024.
    \n\nRavi: That's great to hear. Can you set up a 30-minute meeting for Monday, March 17th, at 10:00 AM to walk Priya and me through them?
    """

    conversation_2 = """Priya: Arjun, I'm reviewing the UI/UX mockups for the user dashboard. Can you confirm if the color palette is final?
    \n\nArjun: Not quite. We're running a quick A/B test on a few options. I'll get you the final hex codes by Tuesday, March 18th.
    \n\nPriya: Understood. Let me know if you need any feedback before then, or if we need to schedule a quick sync.
    """

    conversation_3 = """Ravi: Priya, I heard you had some feedback on the initial mockups. Are we good to move forward with the development phase now?
    \n\nPriya: Almost. There were a few minor adjustments requested for the analytics widgets. The team is making those now. I'll give the final sign-off by March 21st.
    \n\nRavi: Perfect. Once you do, please update the project tracker and notify the dev team to start work.
    """

    conversation_4 = """Sathvik: Arjun, I'm starting to build out the API endpoints. Did you get a chance to review the API contract I sent over last week?
    \n\nArjun: Yes, I went through it yesterday, March 20th. Looks good on my end. I'm starting the front-end integration as soon as I get the go-ahead from Priya.
    \n\nSathvik: Great. Let me know if you run into any issues. I'll be in the office until 6 PM today.
    """

    conversation_5 = """Ravi: Hi Arjun, quick check-in on the overall progress. Are we still on track to hit our target launch date of June 1, 2024?
    \n\nArjun: Yes, all major components are on schedule. The front-end integration is about 75% complete, and we're starting to test some of the more complex user interactions.
    \n\nRavi: Fantastic. Keep me posted on any potential blockers, and let's aim for a full QA review session the last week of May.
    """

    # Add conversations to the vector database using the converstore_agent
    for conv in [conversation_1, conversation_2, conversation_3, conversation_4, conversation_5]:
        response = await Runner.run(
            convstore_agent,
            context=ConvstoreContext(
                conversation=conv,
                vector_database=vector_db
            ),
            input=f"Add this conversation to the database {conv}",
        )
        print(response)


async def test_query():
    query = "The user is Sathvik. Answer the following query : When did Ravi ask me to set up a meeting with Me? I had this convresation with him in last 7 days, todays date is  2025-09-15"

    response = await Runner.run(
        memory_agent,
        context=QueryContext(
            query_engine=QueryEngine(
                vector_db=vector_db,
            )
        ),
        input=query,
    )

    print(response.final_output)
    print_tool_actions(response.new_items)


def print_tool_actions(items):
    """
    Prints a formatted, human-readable summary of tool actions taken by an agent.

    Args:
        items (list): A list of tool call and output items from an agent's response.
    """
    for item in items:
        if isinstance(item, ToolCallItem):
            tool_name = item.raw_item.name
            tool_args = json.loads(item.raw_item.arguments)
            print(f"Agent called tool: '{tool_name}'")
            print(f"  Arguments: {tool_args}")
        elif isinstance(item, ToolCallOutputItem):
            tool_output = item.raw_item
            print(f"Tool returned output:")
            print(f"  Output: {tool_output}")
        elif isinstance(item, MessageOutputItem):
            message = item.raw_item.content[0].text
            print("Agent's final response:")
            print(f"  Response: {message}")


def main():
    # asyncio.run(add_conversations())
    vector_db.get_collection_stats()
    asyncio.run(test_query())


if __name__ == "__main__":
    main()
