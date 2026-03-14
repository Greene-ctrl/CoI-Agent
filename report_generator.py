import json
import os
from LLM import openai_llm

class ReportGenerator:
    def __init__(self, llm=None):
        self.llm = llm if llm else openai_llm()

    async def generate_markdown_report(self, result: dict, topic: str):
        """
        Generates a structured scientific report in Markdown format based on the research results.
        """
        prompt = f"""
        You are a senior scientific writer. Based on the following research findings for the topic "{topic}", generate a comprehensive, professional scientific report in Markdown format.

        The report should include:
        1. **Title**: A catchy and professional scientific title.
        2. **Abstract**: A concise summary of the motivation, novel idea, and proposed experiment.
        3. **Introduction**: Contextualize the problem and the "Chain of Ideas" that led to this work.
        4. **Proposed Methodology**: Detailed description of the novel idea and the experimental design.
        5. **Related Work Summary**: Briefly mention the trends and previous works (entities) that influenced this idea.
        6. **Conclusion and Future Directions**: Summarize the potential impact and future work.

        Research Results:
        - Idea: {json.dumps(result.get('idea'))}
        - Experiment: {result.get('experiment')}
        - Trend: {result.get('trend')}
        - Future: {result.get('future')}
        - Entities: {result.get('entities')}

        Output strictly the Markdown content.
        """

        messages = [{"role": "system", "content": "You are a professional scientific report generator."},
                    {"role": "user", "content": prompt}]

        report_content = await self.llm.response_async(messages, max_tokens=8000)
        return report_content

    def save_report(self, content, filepath="report.md"):
        with open(filepath, "w") as f:
            f.write(content)
        print(f"Report saved to {filepath}")
        return filepath
