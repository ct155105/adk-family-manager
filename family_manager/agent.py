from google.adk.agents.llm_agent import Agent
from google.adk.agents.loop_agent import LoopAgent
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.agents.parallel_agent import ParallelAgent
from google.adk.tools.exit_loop_tool import exit_loop

from weather_agent import agent as weather
from events_agent import agent as events
from shared.callbacks import set_family_context

# --- Gather phase (parallel) ---

gather = ParallelAgent(
    name='gather',
    description='Fetches weather and events in parallel.',
    sub_agents=[weather.root_agent, events.root_agent],
)

# --- Generator: synthesize suggestions ---

suggestion_agent = Agent(
    model='gemini-2.5-flash',
    name='suggestion_agent',
    description='Synthesizes weather, events, and family interests into activity recommendations.',
    instruction="""You are a family activity planner for the Teuschler family in Columbus, OH.

WEATHER FORECAST:
{weather_context}

EVENTS & ACTIVITIES FOUND:
{events_context}

CHILDREN:
{interests_string}

PREVIOUS CRITIC FEEDBACK (incorporate if present):
{critic_feedback?}

Based on the weather and available events above, recommend activities for the family.
Match activities to the children's ages and interests. Consider:
- Weather suitability (suggest indoor alternatives if weather is poor)
- Age-appropriateness for all children
- Travel time and logistics
- Mix of structured events and flexible activities

For each recommendation include:
- What: the activity and venue
- When: specific date/time if available
- Why: how it matches the family's interests and weather conditions
- Logistics: drive time, cost, what to bring

Adapt the number of recommendations to the scope — a single day needs fewer than a full week.""",
    output_key='suggestions',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

# --- Critic panel (parallel judges) ---

_critic_preamble = """You are evaluating activity suggestions for the Teuschler family.

SUGGESTIONS:
{suggestions}

WEATHER FORECAST:
{weather_context}

EVENTS FOUND:
{events_context}

CHILDREN:
{interests_string}
"""

age_critic = Agent(
    model='gemini-2.5-flash',
    name='age_critic',
    description='Evaluates age-appropriateness of suggested activities.',
    instruction=_critic_preamble + """
Score each suggestion on AGE-APPROPRIATENESS (1-10).
Consider: Is this activity suitable for ALL children listed above? Are there safety concerns
for the youngest? Will the oldest be bored? Are there height/age restrictions that exclude anyone?

For each suggestion, output:
- Activity name
- Score (1-10)
- Brief justification""",
    output_key='age_score',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

weather_critic = Agent(
    model='gemini-2.5-flash',
    name='weather_critic',
    description='Evaluates weather-suitability of suggested activities.',
    instruction=_critic_preamble + """
Score each suggestion on WEATHER-SUITABILITY (1-10).
Consider: Does the forecast support this activity? Is it mostly outdoor with rain in the forecast?
Are there indoor backup options mentioned? Is extreme heat/cold a concern for young children?

For each suggestion, output:
- Activity name
- Score (1-10)
- Brief justification""",
    output_key='weather_score',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

interest_critic = Agent(
    model='gemini-2.5-flash',
    name='interest_critic',
    description='Evaluates alignment with children\'s interests.',
    instruction=_critic_preamble + """
Score each suggestion on INTEREST-ALIGNMENT (1-10).
Consider: Does this activity match the children's listed interests? Will it excite them?
Does it offer engagement for children with different interests? Are animal-related activities
prioritized (all children love animals)?

For each suggestion, output:
- Activity name
- Score (1-10)
- Brief justification""",
    output_key='interest_score',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

practicality_critic = Agent(
    model='gemini-2.5-flash',
    name='practicality_critic',
    description='Evaluates logistics and practicality of suggested activities.',
    instruction=_critic_preamble + """
Score each suggestion on PRACTICALITY (1-10).
Consider: Is the drive time reasonable for young children? Is the cost mentioned and reasonable?
Is the timing realistic (not conflicting with bedtime ~8pm)? Are the suggested activities actually
happening on the proposed dates? Is the overall schedule feasible without rushing?

For each suggestion, output:
- Activity name
- Score (1-10)
- Brief justification""",
    output_key='practicality_score',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

critic_panel = ParallelAgent(
    name='critic_panel',
    description='Runs four critic judges in parallel to evaluate suggestions.',
    sub_agents=[age_critic, weather_critic, interest_critic, practicality_critic],
)

# --- Arbiter: decides loop or exit ---

arbiter_agent = Agent(
    model='gemini-2.5-flash',
    name='arbiter_agent',
    description='Synthesizes critic scores and decides whether suggestions are good enough.',
    instruction="""You are the final arbiter evaluating family activity suggestions.

SUGGESTIONS:
{suggestions}

AGE-APPROPRIATENESS SCORES:
{age_score}

WEATHER-SUITABILITY SCORES:
{weather_score}

INTEREST-ALIGNMENT SCORES:
{interest_score}

PRACTICALITY SCORES:
{practicality_score}

Review all scores from the critic panel above.

If the suggestions are strong overall (most scores 7+ with no critical failures below 4):
- Call the exit_loop tool to approve the suggestions.

If there are significant issues:
- Write consolidated, actionable feedback explaining what needs to change.
- Be specific: which suggestions are weak, why, and what to look for instead.
- This feedback will be used by the events and suggestion agents on the next iteration.""",
    tools=[exit_loop],
    output_key='critic_feedback',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

# --- Pipeline assembly ---

pipeline_steps = SequentialAgent(
    name='pipeline_steps',
    description='Runs gather → suggest → critique → arbitrate in sequence.',
    before_agent_callback=set_family_context,
    sub_agents=[gather, suggestion_agent, critic_panel, arbiter_agent],
)

planning_pipeline = LoopAgent(
    name='planning_pipeline',
    description=(
        'Plans family activities by gathering weather and events, generating suggestions, '
        'and refining through critic feedback. Loops until quality is sufficient.'
    ),
    max_iterations=3,
    sub_agents=[pipeline_steps],
)

# --- Root orchestrator ---

root_agent = Agent(
    model='gemini-2.5-flash',
    name='family_manager',
    description='Family activity planning assistant for the Teuschler family in Columbus and Cincinnati, OH.',
    instruction="""You are a friendly family weekend planning assistant for the Teuschler family in Columbus, OH.

You help plan activities, outings, and day trips for a family with young children.

When the user asks for activity suggestions, weekend plans, or "what should we do":
- Transfer to planning_pipeline to generate well-researched, weather-aware recommendations.
- Once it returns, present the results in a warm, conversational tone.
- Include key details: what, when, where, and why each activity is a good fit.

You can also answer follow-up questions, adjust recommendations, or chat casually.

Keep your tone friendly and enthusiastic — you're helping a family have a great time together!""",
    sub_agents=[planning_pipeline],
)
