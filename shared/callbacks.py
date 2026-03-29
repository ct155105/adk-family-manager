"""
Shared ADK callbacks for populating session state before agent execution.
"""

from shared.family import get_children_interests_string
from shared.tools import get_current_date


def set_family_context(callback_context):
    """Populate session state with today's date and children's interests.

    Used as a before_agent_callback on pipeline_steps so all downstream
    agents can reference {today} and {interests_string} in their instructions.
    """
    date_info = get_current_date()
    callback_context.state["today"] = f"{date_info['day_of_week']}, {date_info['today']}"
    callback_context.state["interests_string"] = get_children_interests_string()
    return None
