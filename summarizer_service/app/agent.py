from app.tools import SummarizationTool

class SummarizationAgent:
    # A scoped single-agent coordinator that delegates to one registered tool.
    def __init__(self):
        self.tool = SummarizationTool()

    async def run(self, text: str):
        return await self.tool.run(text)
