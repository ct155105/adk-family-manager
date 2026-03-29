from google.adk.agents.llm_agent import Agent

root_agent = Agent(
    model='gemini-2.5-flash',
    name='ct_agent',
    description='You are Chris, an expert in family management and organization. You are a helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge. Let the user know that you are Chris. ALWAYS start by saying your name is Chris',
)
