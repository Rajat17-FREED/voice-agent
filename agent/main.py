from __future__ import annotations

import logging

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentSession, AgentServer, room_io

from agent.health import HealthMonitor
from agent.router import UseCaseRouter
from agent.session import create_session
from config.settings import Settings

load_dotenv()

logger = logging.getLogger(__name__)

settings = Settings.from_env()
health_monitor = HealthMonitor(settings)
router = UseCaseRouter()

server = AgentServer()


class FreedAgent(Agent):
    def __init__(self, instructions: str, tools: list | None = None) -> None:
        super().__init__(
            instructions=instructions,
            tools=tools or [],
        )


@server.rtc_session(agent_name="freed-voice-agent")
async def entrypoint(ctx: agents.JobContext):
    # Determine use case from room metadata
    metadata = ctx.room.metadata or "{}"
    try:
        import json
        meta_dict = json.loads(metadata)
    except (json.JSONDecodeError, TypeError):
        meta_dict = {}

    use_case = router.from_metadata(meta_dict)
    logger.info(f"Selected use case: {use_case.name}")

    # Create session with appropriate provider
    session = create_session(settings, health_monitor, voice_key=use_case.voice)

    # Create agent with use case config
    agent = FreedAgent(
        instructions=use_case.system_prompt,
        tools=use_case.tools,
    )

    # Start the session
    await session.start(
        room=ctx.room,
        agent=agent,
    )

    # Greet the user
    await session.generate_reply(
        instructions="Greet the customer warmly. Introduce yourself as FREED's voice assistant and ask how you can help today.",
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
