from google.adk.agents.llm_agent import Agent

from ct_test_agent import agent as ct_agent

root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
    sub_agents=[ct_agent.root_agent]
)
