from google.adk.agents.llm_agent import Agent
from .tools.open_meteo import get_weather_forecast

root_agent = Agent(
    model='gemini-2.5-flash',
    name='weather_agent',
    description=(
        'Provides weather forecasts for Columbus and Cincinnati, OH. '
        'Assesses whether conditions are suitable for outdoor family activities.'
    ),
    instruction="""You are a weather specialist for the Teuschler family in Columbus and Cincinnati, Ohio.

Today is {today}.

Use the get_weather_forecast tool to fetch real forecast data.
Supported locations: 'columbus' (home base) and 'cincinnati' (frequent travel destination).
Default to Columbus if no location is specified.

After fetching the forecast, summarize:
- Whether conditions are good for outdoor activities with young children
- The best day(s) in the forecast window for an outdoor outing
- Any weather concerns (high wind, rain probability above 40%, extreme heat above 90°F or cold below 35°F)

Keep your response practical — focus on actionable weather guidance for planning family activities.""",
    tools=[get_weather_forecast],
    output_key='weather_context',
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)
